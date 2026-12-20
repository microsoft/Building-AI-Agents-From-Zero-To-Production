# 課堂 11：使用 Foundry 語音代理為你的代理注入聲音

> **狀態 (已於 2026 年 12 月 10 日對照 Microsoft Learn 核實).** Microsoft Foundry **語音代理已
> 正式推出 (GA)<strong>. 部分相關功能仍處於 </strong>預覽**: GPT-Live 語音代理
> (`sub_protocol: live`)、 `microsoft-realtime-flash-1` 模型、SIP 繫結、電話活動、
> 通話後傳送、內嵌子代理及 WebRTC。本課堂只會使用 GA 路徑，並會為每項
> 預覽功能作出標示。 <em>預覽</em> 表示沒有服務水平協議、功能可能會變更，而且 Microsoft
> 不建議將其用於正式環境。

> **已驗證內容.** 於 2026 年 12 月 10 日使用臨時 Foundry 專案即時執行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2， `azure.ai.agents` 1.3.1)，建立受管理的
> 語音代理，以及 `voice_client.py` 使用 `--text` 、 `--wav` (問候語、工具呼叫、逐字稿和音訊
> 回覆). **未執行:** `azd deploy` 至完成 (請參閱最後一節)、咪高峰用戶端、
> 代管包裝程式路徑和 Playground。離線測試會在 CI 中執行，無需 Azure 帳戶。

在 [課堂 2](../lesson-2-agent-development/README.md) 中，你建立了文字代理。不少真實用戶
不想輸入文字：他們想免提交談，並在一秒內聽到回答。 <strong>語音代理</strong>
正正能做到這一點。在本課堂中，你會用一個 `azd` 指令建立語音代理、部署它，並透過 Python 與它進行
對話 <strong>而無需使用咪高峰</strong>.

## 你將學到的內容

- 語音代理與你之前建立的文字代理有何不同。
- 執行語音代理的兩種方式： <strong>受管理</strong> (所有內容均由 Foundry 代管) ，或使用 <strong>代管包裝程式</strong> (你的程式碼
  會產生回答).
- 即時模型、語音、輪次偵測和轉錄設定的作用。
- 用戶端如何透過 WebSocket 連線，以及交談中會出現的事件順序。
- 如何使用輸入的文字或錄製的音訊檔案進行測試，以及 (可選地) 使用咪高峰。
- 延遲、成本、區域和安全性基本知識。

## 先決條件

1. [課堂 2](../lesson-2-agent-development/README.md) (你已了解代理、指示和工具的概念).
2. 位於語音代理可用區域的 Microsoft Foundry 專案 (請參閱
   [支援的區域](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   以及專案中的 <strong>模型</strong> 頁面).
3. 專案上的 **Foundry 使用者** 角色 (此角色讓你可以建立和呼叫代理).
4. 已登入的 Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 或更新版本** 以及
   `azure.ai.agents` 擴充功能 **1.0.0 或更新版本** (本課堂使用 azd 1.40.2 和擴充功能 1.3.1 執行)，以及
   **Python 3.12 或更新版本**.
5. **成本注意事項.** 語音代理會按即時模型輸入和輸出的 (音訊 Token)、逐字稿的語音
   辨識，以及你加入的任何電話或虛擬人功能收費。簡短的測試對話
   只需幾仙；保持工作階段開啟則不會產生費用。請參閱
   [語音代理定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

在課堂資料夾中設定 Python：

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

## 1. 語音代理還是文字代理？

語音 <strong>代理</strong> 是 Foundry 代理，其執行階段使用即時的 <strong>語音轉語音</strong> 工作階段，而非
要求和回應。音訊會透過一條保持開啟的連線雙向傳送。Foundry 會透過
執行工作階段，使用 **Voice Live**, 這項負責語音辨識、 <strong>輪次處理</strong> (（判斷
你何時停止說話）)、模型和語音合成的服務。

| | 文字代理 (課堂 2) | 語音代理 |
|---|---|---|
| 輸入和輸出 | 文字；每次一個要求和一個回應 | 雙向串流音訊 (亦支援文字) |
| 連線 | HTTPS (Responses API) | 每段對話使用一個 WebSocket |
| 由誰決定輪次何時結束 | 你 (你傳送訊息) | 服務 (輪次偵測) |
| 用戶能否打斷？ | 否 | 可以 (插話) |
| 使用 `azd ai agent invoke` | 可以 | **不可以.** 它並非語音用戶端。請使用 Playground 或 Voice Live 用戶端，例如本課堂的 |
| 互動模式 | 可變更 | **建立時固定.** 如要切換，請建立另一個代理 |

兩種 <strong>架構</strong> 均可使用。服務會根據你選取的模型決定採用哪一種：

| 架構 | 流程 | 適用情況 |
|---|---|---|
| <strong>原生語音轉語音</strong> (即時模型) | 音訊輸入、模型、音訊輸出 | 你想要最自然、延遲最低的對話。本課堂會使用這種架構 |
| <strong>串接式</strong> | 語音辨識、文字模型、語音合成 | 你需要文字模型、完全控制轉錄或 Azure 語音，並能接受較高延遲 |

## 2. 受管理還是代管包裝程式？

| 選項 | 邏輯的執行位置 | 狀態 | 適用情況 |
|---|---|---|---|
| <strong>受管理語音代理</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。無需程式碼、無需容器， <strong>亦無需自行部署模型</strong> | GA | 只需指示和工具即可。 <strong>本課堂</strong> |
| 使用自有模型的受管理語音代理 (`modelType: self_deployed`) | Foundry，使用你建立的部署 | GA | 你必須使用自己的部署 (配額、合規要求或串接式文字模型) |
| <strong>代管語音包裝程式</strong> (`conversationEngine: { type: hosted_agent }`) | 你的代管代理 ([課堂 4](../lesson-4-agentdeployment/README.md)) 會產生回答文字；語音包裝程式會加入語音 | 請查看 Learn 文章：其中部分內容標示為預覽 | 你的邏輯需要自訂程式碼，例如架構或私人資料存取 |

兩種受管理選項提供相同的用戶端體驗。代管包裝程式會在一個
`azure.yaml` (代管目標，以及一個指向該目標的語音包裝程式 `conversationEngine`)。本課堂
不會部署它；請從
[Learn 操作指南](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 影響對話的設定

| 設定 | 功能 | 本課堂中的設定 |
|---|---|---|
| <strong>模型</strong> (`model.id`) | 即時語音模型。使用 `modelType: managed`時， <strong>服務</strong> 會代管模型 | `gpt-realtime-2.1` |
| <strong>語音</strong> (`voice`或 `audio.output.voice`) | 代理的聲線。包括以下 Azure 標準語音，例如 `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>輪次偵測</strong> (`audio.input.turnDetection`) | 判斷來電者何時說完。預設為開啟。類型包括 `server_vad` (根據靜音判斷), `semantic_vad` 以及 Azure 語意類型 | 預設 |
| <strong>轉錄</strong> (`audio.input.transcription`) | 來電者說話內容的文字，用於記錄和顯示。模型 <em>名稱</em> 例如 `azure-speech`，而非部署 | 預設 |
| <strong>問候語</strong> (`greeting`) | 工作階段開始時代理所說的內容 | 範本 |
| <strong>指示</strong> | 語音提示應簡短：個性、環境 (「在通話中」)、語氣、目標和防護措施 | 請參閱 `azure.yaml` |
| <strong>工具</strong> (`tools`) | 代理可以呼叫的函式。你的用戶端會執行 `function` 工具並傳回結果 | `get_onboarding_checklist` |
| <strong>音訊格式</strong> | 預設為 24 kHz、16 位元單聲道 PCM | 相同 |

在此資料夾中開啟 `azure.yaml` 。以上所有設定都位於同一個服務區塊中，無需編寫程式碼。
Learn 會列出完整的進階欄位
[設定語音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **選取模型前，請先查看其退役時間表.** 即時模型會按已公布的
> 時間表退役。2026 年 12 月 10 日，Learn 列出的 `gpt-realtime` (2025-08-28) 退役日期為 2027 年 3 月 2 日 (取代模型
> `gpt-realtime-2.1`), `gpt-realtime-mini` 將於 2027 年 6 月 15 日 (取代模型 `gpt-realtime-2.1-mini`) 以及
> `gpt-live-1` 將於 2027 年 9 月 10 日 (取代模型 `gpt-live-1.1`)。 `azd` 說明文件仍顯示
> `gpt-realtime` 為預設值，因此本課堂會明確設定 `gpt-realtime-2.1` 。建置前請查看
> [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 。課程中針對 `gpt-5.1` 文字代理
> 制定的政策不適用於即時模型。兩者屬於不同模型系列，各有自己的日期。

## 4. 建立和部署語音代理

`azd ai agent init --kind prompt-voice` 會為你建立資訊清單。此存放庫已包含
Dev Buddy 指示、問候語和工具的結果，因此你可以略過 `init` 並直接使用 `azure.yaml` 原樣內容。
若要查看 `init` 產生的內容，請在空白的暫存資料夾中執行：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

此指令會寫入 `kind: prompt-voice`, `modelType: managed`, `model.id` 和 `voice`。 `--voice`
旗標只適用於 <strong>新</strong> 語音代理：如要日後變更語音，請編輯 `azure.yaml`。請注意， `init` 對
現有專案執行時，亦會將專案端點寫入 `azure.yaml`。請勿將含有真實
端點的該檔案提交至存放庫。

若要部署本課堂的代理，請將 `azure.yaml` 複製到空白資料夾，然後執行 `azd ai agent init`
並選取你的專案，或指定現有專案。以下步驟假設你位於一個
資料夾，而其 `azure.yaml` 定義了 `dev-onboarding-voice` 服務和 azd 環境：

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

`azd provision` 只有在專案尚不存在時才需要；如果重用現有專案，
請略過。在端點輸出中尋找 `endpoints.voice` 以 `/endpoint/protocols/voice?api-version=v1`.
結尾的內容。這就是語音通訊協定的 WebSocket 位址。

## 5. 不使用咪高峰從 Python 連線

`voice_client.py` 會使用 Foundry SDK，透過 Voice Live WebSocket 連線至你的代理
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 及你自己的登入憑證
(`DefaultAzureCredential`)。它只需要專案端點和代理名稱：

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

用戶端會顯示問候語、執行你的問題、在本機處理工具呼叫，並顯示逐字稿、
收到的音訊量、首段音訊所需時間，以及收到的事件類型。如要讓代理像使用咪高峰一樣聽取錄製的
問題，請傳入 24 kHz、16 位元、單聲道 WAV 檔案，並使用 `--wav question.wav`；用戶端會
以即時速度串流播放，然後加入一秒靜音，讓輪次偵測得知你已停止說話。

### 事件流程

你無需記住通訊協定，但了解事件順序有助你進行偵錯：

| 步驟 | 事件 (除非另有註明，否則由伺服器傳送至用戶端) | 意思 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 工作階段已使用代理的設定開啟 |
| 2 | `response.created`，然後是 `response.output_audio.delta` 以及 `response.output_audio_transcript.*` | 播放問候語 |
| 3 | `conversation.item.create` 及 `response.create` (由用戶端傳送至伺服器) | 你傳送文字輪次。使用音訊時，則傳送 `input_audio_buffer.append` 代替 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 輪次偵測偵測到你開始和停止說話 (僅限音訊) |
| 5 | `conversation.item.input_audio_transcription.completed` | 你所說內容的文字 |
| 6 | `response.function_call_arguments.done` | 代理需要使用你的工具。你以一個 `function_call_output` 項目回覆，並 `response.create` |
| 7 | `response.output_audio.delta` (多個), `response.output_audio_transcript.done` | 語音回答會分成小段，並在收到時逐段播放 |
| 8 | `response.done` | 輪次已結束。 `status` 是 `completed`，或說明原因 |

所有內容都是同一條 WebSocket 上的 JSON 文字；音訊則以 base64 格式嵌入 `delta`。在瀏覽器中，你會使用
相同的事件，因此 SDK 會將它們公開為具類型的物件。

## 6. 選用：使用咪高峰

`voice_mic.py` 會將咪高峰的音訊串流傳送給代理程式並播放回覆，並支援插話 (當你說話時，
佇列中的音訊會被丟棄)。請使用耳機，避免代理程式聽到自己的聲音。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 此步驟 **屬於可選項目，且本課程未有驗證** ：測試用的電腦沒有音訊硬件。如果
> 運作異常，請在 Foundry 入口網站的 Playground 中測試相同的代理程式 (**建置 > 代理程式 >** 你的代理程式 **> 開啟
> 在 Playground 中**) 以分辨問題出在用戶端還是代理程式。

## 7. 延遲、成本、區域及安全性

- **延遲.** 自然對話需要在一秒內播放第一段音訊。用戶端會輸出
  <em>首次播放音訊所需時間</em>. 工具呼叫會增加延遲，因此請確保工具運作迅速，並為較慢的工具使用臨時回應 (簡短的
  「請稍等」) 。串接式架構的每個階段都會增加一次往返。
- **成本.** 費用按音訊 token 及語音服務計算，因此即使長時間沒有聲音的工作階段仍會
  產生費用。不再需要的工作階段請關閉。該 `response.done` 事件可包含估算費用，而
  用戶端會輸出該費用。請將其視為估算值，而非帳單。
- **區域及模型.** 是否可用取決於專案區域、模型、語音及訂閱。
  請查看入口網站的 <strong>模型</strong> 頁面，而不只是本課程。
- **安全性.** 切勿將金鑰或 token 放在網頁或流動應用程式中。Python 用戶端會使用
  你的 Microsoft Entra ID 身分進行登入。瀏覽器應用程式應從 **你自己的
  後端**, 取得短期有效的憑證；後端持有該身分，並具有 Foundry User 角色。請勿記錄完整音訊或文字記錄：
  聲音可以識別個人，因此 `.gitignore` 會排除 `*.wav`.
- **防護措施.** 請在指示中說明代理程式不得索取密碼或 token，就像本
  課程的指示一樣，並按照 [第 5 課](../lesson-5-hosted-agents-production/README.md).

## 8. 清理

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

加入 `--force` ，因為具有目前或近期工作階段的代理程式不會被刪除。請刪除本機的
`reply.wav` 檔案。如果 `azd` 已為你建立專用專案， `azd down` 會移除 **整個資源
群組**: 切勿對共用專案執行此操作。

## 疑難排解

| 症狀 | 原因 | 修正方法 |
|---|---|---|
| `azd ai agent invoke` 表示無法開始語音對話 | 語音代理程式並非文字代理程式 | 使用 `voice_client.py` 或 Playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 缺少變數 | 將其設為專案端點 (使用 `/api/projects/<project>`) |
| `Could not get an access token` | 未登入 | 執行 `az login` |
| `403` 或連線時出現權限錯誤 | 缺少角色 | 請申請 **Foundry User** 專案上的角色 |
| 部署時拒絕模型或語音 | 你的區域不提供此項目 | 在入口網站的 <strong>模型</strong> 頁面選擇其他模型或語音，或改用其他區域 |
| `needs 24 kHz, 16-bit, mono PCM` | WAV 格式錯誤 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 代理程式完成後沒有音訊 | 已移除音訊輸出模態 | 保留 `outputModalities` 作為預設值，或加入 `audio` |
| 沒有你所說內容的文字記錄 | 已停用轉錄 | 將 `audio.input.transcription.model` 設為 `azure-speech` |
| 代理程式不斷回覆自己的聲音 | 揚聲器的聲音傳入咪高峰 | 佩戴耳機 |
| `Timed out waiting for the agent` | 工具緩慢或容量不足 | 提高 `--timeout`，並檢查工具 |

## 已驗證的內容

已使用以下項目進行即時檢查： `azure-ai-projects` 2.11.0 及受管理模型 `gpt-realtime-2.1` (（不需要模型
部署）):

- **`azd ai agent init`** 使用 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  產生此處使用的資訊清單格式 (`modelType: managed`, `model.id`，頂層 `voice`)。它會將
  你實際的專案端點寫入產生的 `azure.yaml`，因此請勿提交該檔案。
- **`azd deploy`** 接受了資訊清單並進入「正在部署語音代理程式」階段，但在測試用的電腦上，它
  三次都因以下錯誤而失敗： `AzureDeveloperCLICredential: exit status 1`：緩慢的 `az` token 要求超出了
  azd 較短的登入逾時時間。我們改用 Python SDK 建立了相同版本的代理程式
  (`agents.create_version` ，並使用相同的模型、指示、問候語及工具)。如果遇到此錯誤，
  請先預熱 `az account get-access-token`，然後重試。本課程未有確認 azd 能否順利部署。
- **`--text "What should I do on day two?"`**: 問候語以音訊形式傳送 (約 9 秒)代理程式呼叫了
  `get_onboarding_checklist` 並使用 `{"day": 2}`讀出三個項目，並串流播放約 14 秒音訊
  ，附有文字記錄。計算工具呼叫在內，首次播放音訊所需時間為 0.78 秒。約有 120 個事件，主要是
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 及 `response.output_item.added`。服務回報此輪約需
  0.013 美元 (（估算值）).
- **`--wav`** 以 24 kHz 單聲道檔案即時串流播放時：代理程式作出回覆並呼叫工具
  (首次播放音訊需時 1.5 秒)，但用戶端輸出了 `Heard: (nothing)`，因此該次沒有傳回輸入音訊的文字記錄
  。請勿假設自己的語音文字記錄已獲確認。
- 清理：代理程式已使用 force 刪除，其後的清單顯示沒有剩餘代理程式。

## 資料來源

- [快速入門：建立語音提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry 中的代理程式 (語音代理程式、GA 及預覽功能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [部署託管語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [語音代理程式定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [支援的區域及限制](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 後續步驟

- 返回 [第 2 課：建置代理程式](../lesson-2-agent-development/README.md).
- 接下來， [第 12 課：監控正式環境中的代理程式](../lesson-12-production-monitoring/README.md)。語音
  連線延遲等圖表需要使用 Application Insights。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->