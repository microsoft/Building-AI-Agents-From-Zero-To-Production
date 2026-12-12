# 課程 11：透過 Foundry 語音代理程式，為你的代理程式注入聲音

> **狀態 (已於 2026 年 12 月 10 日對照 Microsoft Learn 核實).** Microsoft Foundry **語音代理程式已
> 正式推出 (GA)<strong>. 當中有幾項功能仍屬於 </strong>預覽**: GPT-Live 語音代理程式
> (`sub_protocol: live`)、 `microsoft-realtime-flash-1` 模型、SIP 繫結、電話推廣活動、
> 通話後傳送、內嵌子代理程式及 WebRTC。本課程只使用 GA 路徑，並為每項
> 預覽功能 <em>預覽</em> 表示不受服務水平協議保障、功能可能會變更，而且 Microsoft
> 不建議在正式環境中使用。

> **已驗證的內容.** 於 2026 年 12 月 10 日使用一次性 Foundry 專案即時執行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2、 `azure.ai.agents` 1.3.1)，建立受管理的
> 語音代理程式，以及 `voice_client.py` 透過 `--text` 和 `--wav` (問候語、工具呼叫、文字記錄和音訊
> 回傳). **未執行:** `azd deploy` 至完成 (請參閱最後一節)、咪高峰用戶端、
> 託管包裝層路徑和 playground。離線測試會在 CI 中執行，無需 Azure 帳戶。

在 [第 2 課](../lesson-2-agent-development/README.md) 中，你建立了文字代理程式。很多真實用戶不
想打字：他們想免提交談，並在一秒內聽到回答。 <strong>語音代理程式</strong>
正正可以做到這一點。在本課程中，你只需使用一個 `azd` 指令建立代理程式、部署它，並透過 Python 與它進行
對話 <strong>而無需咪高峰</strong>.

## 你將學到的內容

- 語音代理程式與你之前建立的文字代理程式有何不同。
- 執行語音代理程式的兩種方式： <strong>受管理</strong> (由 Foundry 託管所有項目) 或 <strong>託管包裝層</strong> (你的程式碼
  會產生答案).
- 即時模型、語音、輪次偵測和轉錄設定的作用。
- 用戶端如何透過 WebSocket 連線，以及對話中事件出現的次序。
- 如何使用文字輸入或錄製的音訊檔案進行測試，以及 (可選地) 使用咪高峰。
- 延遲、成本、區域和安全性基礎知識。

## 先決條件

1. [第 2 課](../lesson-2-agent-development/README.md) (你已了解代理程式、指示和工具是甚麼).
2. 位於提供語音代理程式的區域中的 Microsoft Foundry 專案 (請參閱
   [支援的區域](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   以及專案中的 <strong>模型</strong> 頁面).
3. 專案上的 **Foundry 使用者** 角色 (此角色讓你可以建立和呼叫代理程式).
4. 已登入的 Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 或更新版本** 並安裝
   `azure.ai.agents` 擴充功能 **1.0.0 或更新版本** (本課程使用 azd 1.40.2 和擴充功能 1.3.1 執行)，以及
   **Python 3.12 或更新版本**.
5. **成本提示.** 語音代理程式會按即時模型輸入和輸出 (音訊 token)、文字記錄的語音
   辨識，以及你新增的任何電話或虛擬人功能收費。一次簡短的測試對話
   只需幾仙；保持工作階段開啟則不會。請參閱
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

語音 <strong>代理程式</strong> 是 Foundry 代理程式，其執行階段是即時的 <strong>語音轉語音</strong> 工作階段，而非
請求與回應。音訊會透過一條保持開啟的連線雙向傳送。Foundry 會透過
Voice Live **執行工作階段；這項服務負責語音**, 辨識、 <strong>輪次交替</strong> (即判斷
你何時停止說話)、模型和語音合成。

| | 文字代理程式 (第 2 課) | 語音代理程式 |
|---|---|---|
| 輸入和輸出 | 文字；一次請求和一次回應 | 雙向串流音訊 (亦可使用文字) |
| 連線 | HTTPS (Responses API) | 每段對話使用一個 WebSocket |
| 由誰決定輪次何時結束 | 你 (由你傳送訊息) | 服務 (輪次偵測) |
| 用戶可否插話？ | 否 | 可以 (插話) |
| 使用 `azd ai agent invoke` | 可以 | **否.** 它不是語音用戶端。請使用 playground 或 Voice Live 用戶端，例如本課程的 |
| 互動模式 | 可變更 | **建立時固定.** 如要切換，請建立另一個代理程式 |

有兩種 <strong>架構</strong> 。服務會根據你選取的模型決定使用哪一種：

| 架構 | 流程 | 適用情況 |
|---|---|---|
| <strong>原生語音轉語音</strong> (即時模型) | 音訊輸入、模型、音訊輸出 | 你想要最自然、延遲最低的對話。本課程使用此架構 |
| <strong>串接式</strong> | 語音辨識、文字模型、語音合成 | 你需要文字模型、完全控制轉錄或 Azure 語音，並可接受較高延遲 |

## 2. 受管理還是託管包裝層？

| 選項 | 邏輯的執行位置 | 狀態 | 適用情況 |
|---|---|---|---|
| <strong>受管理語音代理程式</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。無需程式碼、無需容器， <strong>也無需自行部署模型</strong> | GA | 只需指示和工具即可。 <strong>本課程</strong> |
| 使用自有模型的受管理語音代理程式 (`modelType: self_deployed`) | Foundry，使用你建立的部署 | GA | 你必須使用自己的部署 (配額、合規要求或串接式文字模型) |
| <strong>託管語音包裝層</strong> (`conversationEngine: { type: hosted_agent }`) | 你的託管代理程式 ([第 4 課](../lesson-4-agentdeployment/README.md)) 會產生答案文字；語音包裝層會新增語音功能 | 請查看 Learn 文章：其中部分內容標示為預覽 | 你的邏輯需要自訂程式碼，例如使用架構或存取私人資料 |

兩種受管理選項提供相同的用戶端體驗。託管包裝層會在一個
`azure.yaml` (中加入兩項服務：託管目標，以及透過 `conversationEngine`)連接到目標的語音包裝層。本課程
不會部署它；請從
[Learn 操作指南](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 影響對話的設定

| 設定 | 作用 | 本課程中的設定 |
|---|---|---|
| <strong>模型</strong> (`model.id`) | 即時語音模型。使用 `modelType: managed`時， <strong>服務</strong> 會負責託管 | `gpt-realtime-2.1` |
| <strong>語音</strong> (`voice`或 `audio.output.voice`) | 代理程式的聲音。Azure 標準語音，例如 `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>輪次偵測</strong> (`audio.input.turnDetection`) | 判斷來電者何時說完。預設為開啟。類型包括 `server_vad` (根據靜音判斷), `semantic_vad` 以及 Azure 語意類型 | 預設值 |
| <strong>轉錄</strong> (`audio.input.transcription`) | 來電者說話內容的文字，用於記錄和顯示。模型 <em>名稱</em> 例如 `azure-speech`，而非部署名稱 | 預設值 |
| <strong>問候語</strong> (`greeting`) | 工作階段開始時代理程式說的話 | 範本 |
| <strong>指示</strong> | 語音提示應簡短：個性、環境 (「正在通話」)、語氣、目標和防護措施 | 請參閱 `azure.yaml` |
| <strong>工具</strong> (`tools`) | 代理程式可呼叫的函式。你的用戶端會執行 `function` 工具並傳回結果 | `get_onboarding_checklist` |
| <strong>音訊格式</strong> | 預設為 24 kHz、16 位元、單聲道 PCM | 相同 |

開啟 `azure.yaml` 這個資料夾中的檔案。以上所有設定都位於一個服務區塊中，無需編寫程式碼。
Learn 列出了所有進階欄位
[設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **選擇模型前，請先查看退役時間表.** 即時模型會按照已公布的
> 時間表退役。2026 年 12 月 10 日，Learn 列出的退役日期為 `gpt-realtime` (2025-08-28) 2027 年 3 月 2 日 (替代模型
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027 年 6 月 15 日 (替代模型 `gpt-realtime-2.1-mini`) 以及
> `gpt-live-1` 2027 年 9 月 10 日 (替代模型 `gpt-live-1.1`)。 `azd` 說明文件仍將
> `gpt-realtime` 列為預設值，因此本課程會明確設定 `gpt-realtime-2.1` 。建置前請查看
> [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 。課程中適用於 `gpt-5.1` 文字代理程式的政策不適用於即時模型。它們
> 屬於不同的模型系列，各自有不同的日期。

## 4. 建立和部署語音代理程式

`azd ai agent init --kind prompt-voice` 會為你建立資訊清單。本存放庫已包含
包含 Dev Buddy 指示、問候語和工具的結果，因此你可以略過 `init` 並直接使用 `azure.yaml` 原有內容。
如要查看 `init` 會產生甚麼內容，請在空白的暫存資料夾中執行：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

此指令會寫入 `kind: prompt-voice`, `modelType: managed`, `model.id` 和 `voice`。 `--voice`
旗標只適用於 <strong>新</strong> 語音代理程式：如要日後更改語音，請編輯 `azure.yaml`。請注意， `init` 對
現有專案執行時，也會將專案端點寫入 `azure.yaml`。請勿提交包含真實
端點的檔案。

如要部署本課程的代理程式，請將 `azure.yaml` 複製到空白資料夾，然後執行 `azd ai agent init`
並選擇你的專案，或指定現有專案。以下步驟假設你位於一個
資料夾中，而其中的 `azure.yaml` 會定義 `dev-onboarding-voice` 服務和 azd 環境：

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

`azd provision` 只有在專案尚未存在時才需要；如要重用現有專案，
請略過。在端點輸出中，尋找以 `endpoints.voice` 結尾的項目 `/endpoint/protocols/voice?api-version=v1`.
那就是語音通訊協定的 WebSocket 位址。

## 5. 不使用咪高峰，從 Python 連線

`voice_client.py` 會使用 Foundry SDK，透過 Voice Live WebSocket 連接到你的代理程式
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 和你自己的登入資料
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

用戶端會列印問候語、執行你的問題、在本機處理任何工具呼叫，並列印文字記錄、
傳回的音訊量、首段音訊所需時間，以及收到的事件類型。如要讓代理程式像使用咪高峰一樣，聆聽已錄製的
問題，請傳入 24 kHz、16 位元、單聲道 WAV 檔案，並使用 `--wav question.wav`；用戶端會
以即時速度串流傳送音訊，然後再傳送一秒靜音，讓輪次偵測得知你已停止說話。

### 事件流程

你無需記住通訊協定，但了解事件次序有助你除錯：

| 步驟 | 事件 (除非另有註明，否則由伺服器傳送至用戶端) | 含義 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 工作階段已使用代理程式設定開啟 |
| 2 | `response.created`，接著是 `response.output_audio.delta` 和 `response.output_audio_transcript.*` | 問候語開始播放 |
| 3 | `conversation.item.create` 和 `response.create` (由用戶端傳送至伺服器) | 你傳送一個文字輪次。使用音訊時，你會改為傳送 `input_audio_buffer.append` 代替 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 輪次偵測發現你開始和停止說話 (僅限音訊) |
| 5 | `conversation.item.input_audio_transcription.completed` | 你所說內容的文字 |
| 6 | `response.function_call_arguments.done` | 代理程式需要使用你的工具。你以一個 `function_call_output` 項目回覆，並 `response.create` |
| 7 | `response.output_audio.delta` (多個), `response.output_audio_transcript.done` | 語音回答會分成小段，並在每段到達時播放 |
| 8 | `response.done` | 輪次已結束。 `status` 會 `completed`，或說明原因 |

所有內容都是單一 WebSocket 上的 JSON 文字；音訊則以 base64 嵌入其中 `delta`。
相同的事件，因此 SDK 會將它們公開為具類型的物件。

## 6. 選用：使用咪高峰

`voice_mic.py` 將你的咪高峰音訊串流給代理程式並播放回覆，支援插話功能 (當你說話時，
佇列中的音訊會被丟棄)。請使用耳機，避免代理程式聽到自己的聲音。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 此步驟屬於 **選用，而且本課程未有驗證** ：本課程沒有驗證此功能，因為測試機器沒有音訊硬件。如果
> 出現異常，請在 Foundry 入口網站的遊樂場測試相同的代理程式 (**建置 > 代理程式 >** 你的代理程式 **> 在
> 遊樂場中開啟**) 以區分用戶端問題和代理程式問題。

## 7. 延遲、成本、區域與安全性

- **延遲.** 自然對話需要在遠低於一秒的時間內播放第一段音訊。用戶端會列印
  <em>首次音訊時間</em>. 工具呼叫會增加延遲，因此請確保工具執行快速，並為較慢的工具使用暫時回應 (一段簡短的
  「等一等」) 。對於較慢的工具，請使用這種回應。級聯式架構會為每個階段增加一次傳遞。
- **成本.** 費用按音訊權杖和語音服務計算，因此即使長時間沒有聲音的工作階段仍會
  產生費用。請關閉不再需要的工作階段。 `response.done` 事件可能會包含預估費用，而
  用戶端會列印此費用。請將其視為估算值，而非帳單。
- **區域與模型.** 可用性取決於專案區域、模型、語音和訂閱。
  請查看入口網站的 <strong>模型</strong> 頁面，而不只是本課程。
- **安全性.** 切勿將金鑰或權杖放在網頁或流動應用程式中。Python 用戶端會使用
  你的 Microsoft Entra ID 身分登入。瀏覽器應用程式應從 **你自己的
  後端**, 取得短期有效的認證；後端會持有該身分及 Foundry User 角色。不要記錄完整音訊或逐字稿：
  語音可以識別個人，因此 `.gitignore` 會排除 `*.wav`.
- **防護措施.** 請在指示中說明代理程式不得索取密碼或權杖，就像
  本課程的指示一樣，並加入內容安全政策，如 [第 5 課](../lesson-5-hosted-agents-production/README.md).

## 8. 清理

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

加入 `--force` 因為有即時或近期工作階段的代理程式，否則不會被刪除。刪除本機
`reply.wav` 檔案。如果 `azd` 為你建立了專用專案， `azd down` 會移除整個 **資源
群組**: 絕不要在你與他人共用的專案上執行。

## 疑難排解

| 症狀 | 原因 | 解決方法 |
|---|---|---|
| `azd ai agent invoke` 顯示無法開始語音對話 | 語音代理程式並非文字代理程式 | 使用 `voice_client.py` 或遊樂場 |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 找不到變數 | 將其設定為專案端點 (使用 `/api/projects/<project>`) |
| `Could not get an access token` | 尚未登入 | 執行 `az login` |
| `403` 或連線時發生權限錯誤 | 缺少角色 | 請要求授予 **Foundry User** 角色至專案 |
| 部署時拒絕模型或語音 | 你所在的區域不提供此項目 | 在入口網站的 <strong>模型</strong> 頁面選擇其他模型或語音，或改用其他區域 |
| `needs 24 kHz, 16-bit, mono PCM` | WAV 格式錯誤 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 代理程式結束時沒有音訊 | 已移除音訊輸出模態 | 保留 `outputModalities` 作為預設值，或加入 `audio` |
| 沒有你所說內容的逐字稿 | 已停用轉錄 | 將 `audio.input.transcription.model` 設定為 `azure-speech` |
| 代理程式不斷回覆自己的聲音 | 揚聲器的聲音傳入咪高峰 | 戴上耳機 |
| `Timed out waiting for the agent` | 工具速度慢或容量不足 | 提高 `--timeout`，並檢查工具 |

## 已驗證的項目

已使用以下版本進行即時測試： `azure-ai-projects` 2.11.0 和受管理模型 `gpt-realtime-2.1` (無需
自行部署模型):

- **`azd ai agent init`** 使用 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  產生此處使用的資訊清單格式 (`modelType: managed`, `model.id`頂層的 `voice`)它會將
  你實際的專案端點寫入產生的 `azure.yaml`，因此不要提交該檔案。
- **`azd deploy`** 接受了資訊清單並進入「正在部署語音代理程式」階段，但在測試機器上，
  三次都因以下原因失敗： `AzureDeveloperCLICredential: exit status 1`：緩慢的 `az` 權杖要求耗盡了
  azd 的短登入逾時時間。我們改用 Python SDK 建立了相同版本的代理程式
  (`agents.create_version` 使用相同的模型、指示、問候語和工具)。如果你遇到此錯誤，
  請先使用 `az account get-access-token`預熱，然後重試。本課程未確認 azd 能否順利部署。
- **`--text "What should I do on day two?"`**: 問候語以音訊形式送達 (大約 9 秒)代理程式呼叫了
  `get_onboarding_checklist` 並使用 `{"day": 2}`讀出三個項目，並串流播放了大約 14 秒的音訊
  並附有逐字稿。包括工具呼叫在內，首次音訊時間為 0.78 秒。事件約有 120 個，主要是
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 和 `response.output_item.added`。服務回報的費用約為
  此輪 0.013 USD (（估算值）).
- **`--wav`** 以 24 kHz 單聲道檔案即時串流時：代理程式作出回覆並呼叫了工具
  (首次音訊在 1.5 秒時送達)，但用戶端列印了 `Heard: (nothing)`，因此沒有傳回輸入逐字稿，這次執行中
  你自己的語音逐字稿尚未確認。
- 清理：代理程式已使用 force 刪除，之後的清單顯示沒有剩餘代理程式。

## 資料來源

- [快速入門：建立語音提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry 中的代理程式 (語音代理程式、正式推出及預覽功能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [部署代管語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [語音代理程式定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [支援的區域和限制](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 下一步

- 返回 [第 2 課：建置代理程式](../lesson-2-agent-development/README.md).
- 接下來， [第 12 課：在正式環境中監控代理程式](../lesson-12-production-monitoring/README.md)。語音
  圖表，例如連線延遲，需要使用 Application Insights。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->