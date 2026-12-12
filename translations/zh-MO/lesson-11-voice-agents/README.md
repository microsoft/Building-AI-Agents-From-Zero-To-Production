# 第 11 課：使用 Foundry 語音代理程式，為你的代理程式加入聲音

> **狀態 (已於 2026 年 12 月 10 日對照 Microsoft Learn 核實).** Microsoft Foundry **語音代理程式已
> 正式推出 (GA)<strong>. 有幾項相關功能仍處於 </strong>預覽**: GPT-Live 語音代理程式
> (`sub_protocol: live`)、 `microsoft-realtime-flash-1` 模型、SIP 綁定、電話活動、
> 通話後傳送、內嵌子代理程式及 WebRTC。本課只會使用 GA 路徑，並標示所有
> 預覽功能。 <em>預覽</em> 代表沒有服務等級協議，功能可能會變更，而且 Microsoft
> 不建議將其用於正式環境。

> **已核實的內容.** 於 2026 年 12 月 10 日使用一次性 Foundry 專案進行即時執行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2， `azure.ai.agents` 1.3.1)，建立受管理的
> 語音代理程式，並使用 `voice_client.py` 執行 `--text` ，取得 `--wav` (問候語、工具呼叫、文字稿及音訊
> 回傳). **未執行:** `azd deploy` 至完成 (請參閱最後一節)、咪高峰用戶端、
> 託管包裝程式路徑及 playground。離線測試會在 CI 中執行，無需 Azure 帳戶。

在 [第 2 課](../lesson-2-agent-development/README.md) 中，你建立了文字代理程式。許多真實用戶不
想打字：他們想免提交談，並在不到一秒內聽到回答。 <strong>語音代理程式</strong>
正正可以做到這一點。本課會使用單一 `azd` 指令建立語音代理程式，部署它，並透過 Python 與它進行
對話 <strong>無需咪高峰</strong>.

## 你將學到的內容

- 語音代理程式與你之前建立的文字代理程式有何不同。
- 執行語音代理程式的兩種方式： <strong>受管理</strong> (由 Foundry 託管所有內容) 或 <strong>託管包裝程式</strong> (你的程式碼
  會產生回答).
- 即時模型、語音、回合偵測及轉錄設定的作用。
- 用戶端如何透過 WebSocket 連線，以及對話中各項事件的先後次序。
- 如何使用文字輸入或錄製的音訊檔案進行測試，以及 (可選擇) 使用咪高峰。
- 延遲、成本、區域及安全性基礎。

## 先決條件

1. [第 2 課](../lesson-2-agent-development/README.md) (你已了解代理程式、指示及工具的概念).
2. 位於提供語音代理程式的區域中的 Microsoft Foundry 專案 (請參閱
   [支援的區域](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   以及專案中的 <strong>模型</strong> 頁面).
3. 專案中的 **Foundry 使用者** 角色 (這讓你可以建立及呼叫代理程式).
4. 已登入的 Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 或更新版本** 以及
   `azure.ai.agents` 擴充功能 **1.0.0 或更新版本** (本課使用 azd 1.40.2 及擴充功能 1.3.1 執行)，以及
   **Python 3.12 或更新版本**.
5. **成本提示.** 語音代理程式會按即時模型的輸入及輸出 (音訊權杖)、語音
   轉錄所需的辨識服務，以及你加入的任何電話或虛擬形象功能收費。簡短的測試對話
   只需數仙；保持工作階段開啟則不會產生這項費用。請參閱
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

語音代理程式是 <strong>語音代理程式</strong> ，是其執行階段採用即時 <strong>語音對語音</strong> 工作階段，而非
請求與回應的 Foundry 代理程式。音訊會透過一條保持開啟的連線雙向傳送。Foundry 會透過
Voice Live <strong>服務處理工作階段</strong>, 該服務負責語音辨識、 <strong>回合交替</strong> (（判斷
你何時停止說話）)、模型及語音合成。

| | 文字代理程式 (第 2 課) | 語音代理程式 |
|---|---|---|
| 輸入及輸出 | 文字；一次請求及一次回應 | 雙向串流音訊 (亦支援文字) |
| 連線 | HTTPS (Responses API) | 每段對話使用一個 WebSocket |
| 由誰決定回合何時結束 | 你 (你傳送訊息) | 服務 (回合偵測) |
| 用戶能否打斷？ | 否 | 可以 (插話) |
| 使用以下方式測試 `azd ai agent invoke` | 可以 | **否.** 它不是語音用戶端。請使用 playground 或 Voice Live 用戶端，例如本課的 |
| 互動模式 | 可變更 | **建立時固定.** 如要切換，請建立另一個代理程式 |

架構 <strong>共有兩種</strong> 架構。服務會根據你選取的模型決定採用哪一種：

| 架構 | 流程 | 適用情況 |
|---|---|---|
| <strong>原生語音對語音</strong> (即時模型) | 音訊輸入、模型、音訊輸出 | 你想要最自然、延遲最低的對話。本課使用此架構 |
| <strong>串接式</strong> | 語音辨識、文字模型、語音合成 | 你需要使用文字模型、完全控制轉錄或 Azure 語音，並接受較高延遲 |

## 2. 受管理還是託管包裝程式？

| 選項 | 執行邏輯的方式 | 狀態 | 適用情況 |
|---|---|---|---|
| <strong>受管理語音代理程式</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。無需程式碼，無需容器， <strong>亦無需自行部署模型</strong> | GA | 只需指示及工具。 <strong>本課</strong> |
| 使用自有模型的受管理語音代理程式 (`modelType: self_deployed`) | Foundry，使用你建立的部署 | GA | 你必須使用自己的部署 (配額、合規要求、串接式文字模型) |
| <strong>託管語音包裝程式</strong> (`conversationEngine: { type: hosted_agent }`) | 你託管的代理程式 ([第 4 課](../lesson-4-agentdeployment/README.md)) 會產生回答文字；語音包裝程式則會加入語音功能 | 請查看 Learn 文章：其中部分內容標示為預覽 | 你的邏輯需要自訂程式碼，例如使用框架或存取私人資料 |

兩種受管理選項提供相同的用戶端體驗。託管包裝程式會將兩項服務組合在一起：
`azure.yaml` (託管目標，以及指向該目標的語音包裝程式，使用 `conversationEngine`)。本課
不會部署它；請從
[Learn 操作指南](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 影響對話的設定

| 設定 | 作用 | 本課中的設定 |
|---|---|---|
| <strong>模型</strong> (`model.id`) | 即時語音模型。使用 `modelType: managed`時， <strong>服務</strong> 會託管模型 | `gpt-realtime-2.1` |
| <strong>語音</strong> (`voice`，或 `audio.output.voice`) | 代理程式的聲音。包括 Azure 標準語音，例如 `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>回合偵測</strong> (`audio.input.turnDetection`) | 判斷來電者何時說完。預設開啟。類型包括 `server_vad` (以靜音為依據), `semantic_vad` 及 Azure 語意類型 | 預設 |
| <strong>轉錄</strong> (`audio.input.transcription`) | 來電者所說內容的文字，用於記錄及顯示。模型 <em>名稱</em> 例如 `azure-speech`，而非部署 | 預設 |
| <strong>問候語</strong> (`greeting`) | 工作階段開始時代理程式會說的內容 | 範本 |
| <strong>指示</strong> | 語音提示應簡短：個性、環境 (「通話中」)、語氣、目標及防護措施 | 請參閱 `azure.yaml` |
| <strong>工具</strong> (`tools`) | 代理程式可呼叫的函式。你的用戶端會執行 `function` 工具並傳回結果 | `get_onboarding_checklist` |
| <strong>音訊格式</strong> | 預設為 24 kHz、16 位元、單聲道 PCM | 相同 |

在此資料夾中開啟 `azure.yaml` 。以上你設定的所有內容都會放在一個服務區塊中，無需編寫程式碼。
Learn 列出所有進階欄位
[設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **選擇模型時，請同時查看退役時間表.** 即時模型會根據已公布的
> 時間表退役。2026 年 12 月 10 日，Learn 列出的退役日期為 `gpt-realtime` (2025-08-28) 2027 年 3 月 2 日 (替代模型
> `gpt-realtime-2.1`), `gpt-realtime-mini` 於 2027 年 6 月 15 日推出 (替代模型 `gpt-realtime-2.1-mini`) 以及
> `gpt-live-1` 於 2027 年 9 月 10 日推出 (替代模型 `gpt-live-1.1`)。 `azd` 說明仍將
> `gpt-realtime` 列為預設值，因此本課會明確設定 `gpt-realtime-2.1` 。建立前請查看
> [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 。課程中針對 `gpt-5.1` 文字代理程式的政策不適用於即時模型。它們
> 屬於獨立的模型系列，各自有不同的日期。

## 4. 建立及部署語音代理程式

`azd ai agent init --kind prompt-voice` 會為你建立資訊清單。本儲存庫已包含
Dev Buddy 指示、問候語及工具的結果，因此你可以略過 `init` 並直接使用 `azure.yaml` 原樣。
如要查看 `init` 產生的內容，請在空白的暫存資料夾中執行：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

此指令會寫入 `kind: prompt-voice`, `modelType: managed`, `model.id` 及 `voice`。 `--voice`
旗標只適用於 <strong>新的</strong> 語音代理程式：如要日後更改語音，請編輯 `azure.yaml`。請注意 `init` 對
現有專案執行時，也會將專案端點寫入 `azure.yaml`。請勿提交含有真實
端點的檔案。

如要部署本課的代理程式，請將 `azure.yaml` 複製到空白資料夾，然後執行 `azd ai agent init`
並選擇你的專案，或指定現有專案。以下步驟假設你身處某個
資料夾，而該資料夾的 `azure.yaml` 用來定義 `dev-onboarding-voice` 服務及 azd 環境：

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

`azd provision` 只有在專案尚不存在時才需要；若重用現有專案，
請略過。在端點輸出中尋找以 `endpoints.voice` 結尾的 `/endpoint/protocols/voice?api-version=v1`.
這就是語音協定的 WebSocket 位址。

## 5. 無需咪高峰，從 Python 連線

`voice_client.py` 會使用 Foundry SDK，透過 Voice Live WebSocket 連線至你的代理程式，
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 並使用你自己的登入資料
(`DefaultAzureCredential`)。它只需要專案端點及代理程式名稱：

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

用戶端會顯示問候語、執行你的問題、本機處理任何工具呼叫，並顯示文字稿、
傳回的音訊量、首段音訊所需時間，以及收到的事件類型。如要讓它像使用咪高峰一樣聽取錄製的
問題，請傳入 24 kHz、16 位元、單聲道 WAV 檔案，並使用 `--wav question.wav`；用戶端會
以即時速度串流音訊，之後再傳送一秒靜音，讓回合偵測識別到你已停止說話。

### 事件流程

你無需背熟協定，但了解事件順序有助於除錯：

| 步驟 | 事件 (除非另有註明，否則方向為伺服器至用戶端) | 含義 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 工作階段已使用代理程式設定開啟 |
| 2 | `response.created`，接著是 `response.output_audio.delta` 以及 `response.output_audio_transcript.*` | 問候語開始播放 |
| 3 | `conversation.item.create` 及 `response.create` (用戶端至伺服器) | 你傳送文字回合。若使用音訊，則改為傳送 `input_audio_buffer.append` 代替 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 回合偵測識別到你開始及停止說話 (僅限音訊) |
| 5 | `conversation.item.input_audio_transcription.completed` | 你所說內容的文字 |
| 6 | `response.function_call_arguments.done` | 代理程式需要呼叫你的工具。你需回覆一個 `function_call_output` 項目及 `response.create` |
| 7 | `response.output_audio.delta` (多個), `response.output_audio_transcript.done` | 語音回答會分成小段，並在每段到達時播放 |
| 8 | `response.done` | 回合已結束。 `status` 是 `completed`，或說明原因 |

所有內容都是同一個 WebSocket 上的 JSON 文字；音訊則以 base64 格式包含在 `delta`之中。在瀏覽器中，你會使用
相同的事件，因此 SDK 會將它們公開為具型別的物件。

## 6. 可選：使用麥克風

`voice_mic.py` 會將麥克風音訊串流至代理程式並播放回答，亦支援插話； (當你說話時，
佇列中的音訊會被丟棄)。請使用耳機，避免代理程式聽到自己的聲音。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 此步驟 **屬於可選項目，且本課程未有驗證** ：測試電腦沒有音訊硬件。如果
> 運作異常，請在 Foundry 入口網站的遊樂場中測試同一個代理程式 (**建置 > 代理程式 >** 你的代理程式 **> 開啟
> 在遊樂場中**) 以區分客戶端問題與代理程式問題。

## 7. 延遲、成本、區域與安全性

- **延遲.** 自然對話需要在不到一秒內收到第一段音訊。客戶端會列印
  <em>首次收到音訊所需時間</em>. 工具呼叫會增加延遲，因此請保持工具快速，並為較慢的工具使用中途回應 (例如簡短的
  「請稍等」) 。串接式架構的每個階段都會增加一次跳轉。
- **成本.** 費用按音訊 token 和語音服務計算，因此即使長時間靜音，工作階段仍會
  產生費用。不再需要的工作階段請予以關閉。此 `response.done` 事件可能會包含估算費用，
  客戶端會將其列印出來。請將其視為估算值，而非帳單。
- **區域與模型.** 可用性取決於專案區域、模型、語音和訂閱。
  請查看入口網站的 <strong>模型</strong> 頁面，而不只是本課程。
- **安全性.** 切勿將金鑰或 token 放入網頁或流動應用程式。Python 客戶端會使用
  你的 Microsoft Entra ID 身分進行登入。瀏覽器應用程式應從 **你自己的
  後端**, 取得短期憑證；後端會持有身分，並具備 Foundry User 角色。請勿記錄完整音訊或轉錄文字：
  語音可以識別個人，因此 `.gitignore` 會排除 `*.wav`.
- **防護措施.** 請在指示中說明代理程式不得索取密碼或 token，正如
  本課程的指示所述，並按 [第 5 課](../lesson-5-hosted-agents-production/README.md).

## 8. 清理

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

執行 `--force` ，因為有即時或近期工作階段的代理程式不會被刪除。請刪除本機
`reply.wav` 檔案。如果 `azd` 為你建立了專用專案， `azd down` 便會移除 **整個資源
群組**: 切勿對共用專案執行此操作。

## 疑難排解

| 症狀 | 原因 | 修正方法 |
|---|---|---|
| `azd ai agent invoke` 顯示無法開始語音對話 | 語音代理程式並非文字代理程式 | 使用 `voice_client.py` 或遊樂場 |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 遺漏變數 | 將其設為專案端點 (並填入 `/api/projects/<project>`) |
| `Could not get an access token` | 尚未登入 | 執行 `az login` |
| `403` 或連線時發生權限錯誤 | 缺少角色 | 請申請 **Foundry User** 專案上的角色 |
| 部署時拒絕模型或語音 | 你的區域不提供此項目 | 在入口網站的 <strong>模型</strong> 頁面選擇其他模型或語音，或改用其他區域 |
| `needs 24 kHz, 16-bit, mono PCM` | WAV 格式錯誤 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 代理程式結束時沒有音訊 | 已移除音訊輸出模態 | 保留 `outputModalities` 作為預設值，或加入 `audio` |
| 沒有你所說內容的轉錄文字 | 已停用轉錄 | 將 `audio.input.transcription.model` 設為 `azure-speech` |
| 代理程式不斷回答自己的話 | 喇叭的聲音傳入麥克風 | 請戴上耳機 |
| `Timed out waiting for the agent` | 工具或容量速度過慢 | 提高 `--timeout`，並檢查工具 |

## 已驗證的內容

已進行即時檢查，使用 `azure-ai-projects` 2.11.0 和受管理模型 `gpt-realtime-2.1` (無需自行部署模型
也不需要):

- **`azd ai agent init`** 使用 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  產生了此處使用的 manifest 格式 (`modelType: managed`, `model.id`，頂層 `voice`)會將
  你的實際專案端點寫入產生的 `azure.yaml`，因此請勿提交該檔案。
- **`azd deploy`** 接受了 manifest 並進入「部署語音代理程式」階段，但在測試電腦上
  三次都因以下原因失敗 `AzureDeveloperCLICredential: exit status 1`：緩慢的 `az` token 請求超出了
  azd 的短登入逾時時間。我們改用 Python SDK 建立了相同版本的代理程式，
  (`agents.create_version` 使用相同的模型、指示、問候語和工具)。如果你遇到此錯誤，
  請先以 `az account get-access-token`預熱，再重試。本課程未能確認 azd 部署成功。
- **`--text "What should I do on day two?"`**: 問候語以音訊形式傳送 (約 9 秒)，代理程式呼叫了
  `get_onboarding_checklist` 並使用 `{"day": 2}`讀回三個項目，串流播放了約 14 秒的音訊
  並附有轉錄文字。計入工具呼叫後，首次收到音訊的時間為 0.78 秒。約有 120 個事件，主要是
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 和 `response.output_item.added`。服務回報的費用約為
  此輪對話 0.013 美元 (（估算值）).
- **`--wav`** 使用 24 kHz 單聲道檔案即時串流時：代理程式作出了回答並呼叫工具
  (首次收到音訊的時間為 1.5 秒)，但客戶端列印了 `Heard: (nothing)`，因此該次執行沒有收到輸入轉錄文字
  。請勿將自己說話內容的轉錄文字視為已確認。
- 清理：代理程式已使用 force 刪除，之後的清單顯示沒有剩餘項目。

## 來源

- [快速入門：建立語音提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry 中的代理程式 (語音代理程式、正式推出及預覽功能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [部署託管語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [語音代理程式的定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [支援的區域與限制](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 下一步

- 返回 [第 2 課：建置代理程式](../lesson-2-agent-development/README.md).
- 接下來， [第 12 課：監控正式環境中的代理程式](../lesson-12-production-monitoring/README.md)。語音
  連線延遲等圖表需要使用 Application Insights。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->