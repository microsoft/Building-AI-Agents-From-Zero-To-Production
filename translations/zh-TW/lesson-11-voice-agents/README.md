# 課程 11：使用 Foundry 語音代理賦予代理聲音

> **狀態 (已於 2026 年 12 月 10 日對照 Microsoft Learn 確認).** Microsoft Foundry **語音代理已
> 正式推出 (GA)<strong>. 周邊仍有一些部分處於 </strong>預覽**: GPT-Live 語音代理
> (`sub_protocol: live`)， `microsoft-realtime-flash-1` 模型、SIP 繫結、電話行銷活動、
> 通話後傳遞、內嵌子代理和 WebRTC。本課程僅使用 GA 路徑，並標示所有
> 預覽功能。 <em>預覽</em> 表示不提供服務等級協定、功能可能變更，而且 Microsoft
> 不建議用於正式環境。

> **已驗證內容.** 於 2026 年 12 月 10 日，在臨時 Foundry 專案上實際執行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2， `azure.ai.agents` 1.3.1)，建立受控
> 語音代理，以及 `voice_client.py` 使用 `--text` 和 `--wav` (問候語、工具呼叫、逐字稿與音訊
> 往返). **未實際執行:** `azd deploy` 至完成 (請參閱最後一節)、麥克風用戶端、
> 託管包裝函式路徑和 Playground。離線測試會在 CI 中執行，無需 Azure 帳戶。

在 [課程 2](../lesson-2-agent-development/README.md) 你建立了文字代理。許多真實使用者不
想打字：他們想免持交談，並在一秒內聽到回答。 <strong>語音代理</strong>
正是如此。本課程將使用單一 `azd` 命令建立並部署一個，然後透過 Python 與它進行
對話 **（無需麥克風）**.

## 學習目標

- 先前建立的文字代理與語音代理有何不同。
- 執行語音代理的兩種方式： <strong>受控</strong> (Foundry 託管所有項目) 或 <strong>託管包裝函式</strong> (你的程式碼
  產生回答).
- 即時模型、語音、回合偵測和轉錄設定的作用。
- 用戶端如何透過 WebSocket 連線，以及對話中事件的發生順序。
- 如何使用輸入文字或錄製的音訊檔案進行測試，以及 (（選擇性地）) 使用麥克風。
- 延遲、成本、區域和安全性基本知識。

## 先決條件

1. [課程 2](../lesson-2-agent-development/README.md) (你已了解代理、指示和工具的概念).
2. 可使用語音代理之區域中的 Microsoft Foundry 專案 (請參閱
   [支援的區域](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   以及專案中的 <strong>模型</strong> 頁面).
3. 專案上的 **Foundry 使用者** 角色 (可讓你建立並呼叫代理).
4. 已登入的 Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 或更新版本** 搭配
   `azure.ai.agents` 擴充功能 **1.0.0 或更新版本** (本課程使用 azd 1.40.2 和擴充功能 1.3.1 執行)，以及
   **Python 3.12 或更新版本**.
5. **成本注意事項.** 語音代理會依即時模型輸入和輸出 (音訊權杖)、語音
   轉錄的辨識，以及你新增的任何電話或虛擬人功能計費。簡短的測試對話
   僅需幾美分；讓工作階段保持開啟則不會產生費用。請參閱
   [語音代理定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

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

## 1. 語音代理還是文字代理？

一種 <strong>語音代理</strong> 是 Foundry 代理，其執行階段是即時的 <strong>語音對語音</strong> 工作階段，而非
請求與回應。音訊會透過單一開啟的連線雙向傳輸。Foundry 透過
語音即時 **Voice Live**, （負責語音辨識、 <strong>回合交替</strong> (（判斷
你何時停止說話）)）、模型和語音合成的服務）執行工作階段。

| | 文字代理 (課程 2) | 語音代理 |
|---|---|---|
| 輸入和輸出 | 文字，一個請求和一個回應 | 雙向串流音訊 (也支援文字) |
| 連線 | HTTPS (Responses API) | 每段對話使用一個 WebSocket |
| 由誰判定回合結束 | 你 (你傳送訊息) | 服務 (回合偵測) |
| 使用者能否插話？ | 否 | 是 (插話) |
| 使用 `azd ai agent invoke` | 是 | **否.** 這不是語音用戶端。請使用 Playground 或 Voice Live 用戶端，例如本課程的 |
| 互動模式 | 可變更 | **建立時即固定.** 若要切換，請建立另一個代理 |

種 <strong>架構</strong> 可供選擇。服務會根據你選取的模型決定架構：

| 架構 | 流程 | 適用情境 |
|---|---|---|
| <strong>原生語音對語音</strong> (即時模型) | 音訊輸入、模型、音訊輸出 | 你想要最自然且延遲最低的對話。本課程採用此架構 |
| <strong>串接式</strong> | 語音辨識、文字模型、語音合成 | 你需要文字模型、完全掌控轉錄或 Azure 語音，並可接受較高延遲 |

## 2. 受控或託管包裝函式？

| 選項 | 邏輯的執行位置 | 狀態 | 適用情境 |
|---|---|---|---|
| <strong>受控語音代理</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。無需程式碼、容器， <strong>也無需自行部署模型</strong> | GA | 只需指示和工具。 <strong>本課程</strong> |
| 使用自有模型的受控語音代理 (`modelType: self_deployed`) | Foundry，使用你建立的部署 | GA | 必須使用自己的部署 (配額、合規性、串接式文字模型) |
| <strong>託管語音包裝函式</strong> (`conversationEngine: { type: hosted_agent }`) | 你託管的代理 ([課程 4](../lesson-4-agentdeployment/README.md)) 產生回答文字；語音包裝函式會加入語音 | 請查看 Learn 文章：部分內容標示為預覽 | 你的邏輯需要自訂程式碼，例如架構或私人資料存取 |

兩種受控選項提供相同的用戶端體驗。託管包裝函式會在一個
`azure.yaml` (託管目標和指向該目標的語音包裝函式 `conversationEngine`)中加入兩項服務。本課程
不會部署它；請從
[Learn 操作指南](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 影響對話的設定

| 設定 | 功能 | 本課程中的設定 |
|---|---|---|
| <strong>模型</strong> (`model.id`) | 即時語音模型。使用 `modelType: managed`時， <strong>服務</strong> 會託管模型 | `gpt-realtime-2.1` |
| <strong>語音</strong> (`voice`或 `audio.output.voice`) | 代理的聲音。Azure 標準語音，例如 `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>回合偵測</strong> (`audio.input.turnDetection`) | 呼叫者何時說完。預設為開啟。類型包括 `server_vad` (依靜音判定), `semantic_vad` 以及 Azure 語意類型 | 預設值 |
| <strong>轉錄</strong> (`audio.input.transcription`) | 呼叫者所說內容的文字，可用於記錄和顯示。模型 <em>名稱</em> 例如 `azure-speech`，而非部署 | 預設值 |
| <strong>問候語</strong> (`greeting`) | 工作階段開始時代理說的內容 | 範本 |
| <strong>指示</strong> | 語音提示應簡短：個性、環境 (「通話中」)、語氣、目標、限制 | 請參閱 `azure.yaml` |
| <strong>工具</strong> (`tools`) | 代理可呼叫的函式。你的用戶端會執行 `function` 工具並傳回結果 | `get_onboarding_checklist` |
| <strong>音訊格式</strong> | 預設為 24 kHz、16 位元、單聲道 PCM | 相同 |

開啟 `azure.yaml` 此資料夾中的檔案。以上設定都集中在一個服務區塊中，無需編寫程式碼。
Learn 會列出完整的進階欄位
[設定語音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **選擇模型前，請先查看淘汰時程.** 即時模型會依已公布的
> 時程淘汰。2026 年 12 月 10 日，Learn 列出 `gpt-realtime` (2025-08-28) 將於 2027 年 3 月 2 日淘汰 (替代模型
> `gpt-realtime-2.1`), `gpt-realtime-mini` 將於 2027 年 6 月 15 日淘汰 (替代模型 `gpt-realtime-2.1-mini`) 以及
> `gpt-live-1` 將於 2027 年 9 月 10 日淘汰 (替代模型 `gpt-live-1.1`)。該 `azd` 說明仍將
> `gpt-realtime` 設為預設值，因此本課程會明確設定 `gpt-realtime-2.1` 。請查看
> [模型淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 再進行建置。課程中針對 `gpt-5.1` 文字代理的政策不適用於即時模型。它們
> 是有各自日期的獨立模型系列。

## 4. 建立並部署語音代理

`azd ai agent init --kind prompt-voice` 會為你建立資訊清單。本儲存庫已包含
Dev Buddy 指示、問候語和工具的結果，因此你可以略過 `init` 並使用 `azure.yaml` 原樣。
產生的內容 `init` 若要查看，請在空白的暫存資料夾中執行：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

此命令會寫入 `kind: prompt-voice`, `modelType: managed`, `model.id` 和 `voice`。此 `--voice`
旗標僅適用於 <strong>新的</strong> 語音代理：若要稍後變更語音，請編輯 `azure.yaml`。注意， `init` 對
現有專案執行時，也會將專案端點寫入 `azure.yaml`。請勿提交含有真實
端點的該檔案。

若要部署本課程的代理，請將 `azure.yaml` 複製到空資料夾，然後執行 `azd ai agent init`
並選擇你的專案，或指定已建立的專案。以下步驟假設你位於某個
資料夾中，其 `azure.yaml` 定義 `dev-onboarding-voice` 服務和 azd 環境：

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

`azd provision` 僅在專案尚不存在時才需要；若要重複使用現有專案，
請略過。在端點輸出中尋找 `endpoints.voice` 以 `/endpoint/protocols/voice?api-version=v1`.
結尾的項目。這就是語音通訊協定的 WebSocket 位址。

## 5. 不使用麥克風從 Python 連線

`voice_client.py` 會使用 Foundry SDK，透過 Voice Live WebSocket 連線至你的代理
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 和你自己的登入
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

用戶端會列印問候語、執行你的問題、在本機處理任何工具呼叫，並列印逐字稿、
傳回的音訊量、首段音訊的時間，以及收到的事件類型。若要讓它像麥克風一樣接收錄製的
問題，請傳入 24 kHz、16 位元、單聲道 WAV 檔案，並加上 `--wav question.wav`；用戶端
會以即時速度串流該音訊，接著傳送一秒的靜音，讓回合偵測知道你已停止說話。

### 事件流程

你不需要記住通訊協定，但了解順序有助於偵錯：

| 步驟 | 事件 (除非另有註明，否則是伺服器傳送至用戶端) | 意義 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 工作階段已使用代理的設定開啟 |
| 2 | `response.created`，接著 `response.output_audio.delta` 和 `response.output_audio_transcript.*` | 播放問候語 |
| 3 | `conversation.item.create` 以及 `response.create` (用戶端傳送至伺服器) | 你傳送文字回合。若使用音訊，則改傳送 `input_audio_buffer.append` 取代 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 回合偵測偵測到你開始及停止說話 (僅限音訊) |
| 5 | `conversation.item.input_audio_transcription.completed` | 你所說內容的文字 |
| 6 | `response.function_call_arguments.done` | 代理要求呼叫你的工具。你以 `function_call_output` 項目回覆，並傳送 `response.create` |
| 7 | `response.output_audio.delta` (多個), `response.output_audio_transcript.done` | 以小段區塊傳回的語音回答，你可以在收到時播放 |
| 8 | `response.done` | 回合已結束。 `status` 是 `completed`，或指出原因 |

所有內容都是同一個 WebSocket 上的 JSON 文字；音訊則以 base64 格式嵌入 `delta`。在瀏覽器中，您會使用
相同的事件，因此 SDK 會將它們公開為具型別的物件。

## 6. 選用：使用麥克風

`voice_mic.py` 會將您的麥克風串流傳送至代理程式並播放回覆，且支援插話功能 (當您說話時，
佇列中的音訊會被丟棄)。請使用耳機，避免代理程式聽到自己的聲音。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 此步驟 **為選用，且本課程未驗證** ：測試用電腦沒有音訊硬體。如果
> 運作不正常，請在 Foundry 入口網站的遊樂場中測試相同的代理程式 (**建置 > 代理程式 >** 您的代理程式 **> 在
> 遊樂場中開啟**) ，以釐清問題出在用戶端還是代理程式。

## 7. 延遲、成本、區域與安全性

- **延遲.** 自然對話需要在不到一秒內播放第一段音訊。用戶端會印出
  <em>首次音訊時間</em>. 工具呼叫會增加延遲，因此請讓工具保持快速，並為較慢的工具使用暫時回覆 (簡短的
  「稍等一下」) 。階段式架構的每個階段都會增加一次往返延遲。
- **成本.** 費用取決於音訊權杖和語音服務，因此即使工作階段中長時間沒有聲音，仍會
  產生費用。不再需要的工作階段請予以關閉。 `response.done` 事件可能會包含預估費用，
  用戶端會將其印出。請將它視為估算值，而非帳單。
- **區域與模型.** 可用性取決於專案區域、模型、語音和訂用帳戶。
  請查看入口網站的 <strong>模型</strong> 頁面，而不只是本課程。
- **安全性.** 切勿將金鑰或權杖放在網頁或行動應用程式中。Python 用戶端會使用您的
  Microsoft Entra ID 身分識別登入。瀏覽器應用程式應從 **您自己的
  後端**, 取得短效憑證；後端持有身分識別，並具備 Foundry User 角色。請勿記錄完整音訊或逐字稿：
  聲音可以用來識別個人，因此 `.gitignore` 不會包含 `*.wav`.
- **防護措施.** 請在指示中說明代理程式不得索取密碼或權杖，就像本課程的指示一樣，並加入內容安全原則，如
  第 5 課 [所示。](../lesson-5-hosted-agents-production/README.md).

## 8. 清理

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

加入 `--force` ，因為代理程式有進行中或近期的工作階段時，否則便無法刪除。請刪除本機
`reply.wav` 檔案。如果 `azd` 為您建立了專用專案， `azd down` 便會移除 **整個資源
群組**: 切勿對共用專案執行此操作。

## 疑難排解

| 症狀 | 原因 | 修正方式 |
|---|---|---|
| `azd ai agent invoke` 顯示無法啟動語音對話 | 語音代理程式不是文字代理程式 | 請使用 `voice_client.py` 或遊樂場 |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 缺少變數 | 將它設為專案端點 (使用 `/api/projects/<project>`) |
| `Could not get an access token` | 尚未登入 | 執行 `az login` |
| `403` 或連線時發生權限錯誤 | 缺少角色 | 請要求授予 **Foundry User** 專案上的角色 |
| 部署時拒絕模型或語音 | 您所在的區域不支援 | 請在入口網站的 <strong>模型</strong> 頁面選擇其他模型或語音，或改用其他區域 |
| `needs 24 kHz, 16-bit, mono PCM` | WAV 格式錯誤 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 代理程式完成後沒有音訊 | 已移除音訊輸出模態 | 請將 `outputModalities` 保留為預設值，或納入 `audio` |
| 沒有您說話內容的逐字稿 | 已停用轉錄 | 將 `audio.input.transcription.model` 設為 `azure-speech` |
| 代理程式不斷回應自己的聲音 | 喇叭聲音被麥克風收進去 | 請戴上耳機 |
| `Timed out waiting for the agent` | 工具速度慢或容量不足 | 提高 `--timeout`，並檢查工具 |

## 已驗證的項目

已在實際環境中檢查，使用 `azure-ai-projects` 2.11.0 和受管理的模型 `gpt-realtime-2.1` (（不需要自行部署模型
）：):

- **`azd ai agent init`** 使用 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  產生此處使用的資訊清單格式 (`modelType: managed`, `model.id`，頂層 `voice`)。它會將
  您實際的專案端點寫入產生的 `azure.yaml`，因此請勿提交該檔案。
- **`azd deploy`** 接受了資訊清單並進入「部署語音代理程式」階段，但在測試用電腦上
  三次都因下列錯誤失敗 `AzureDeveloperCLICredential: exit status 1`：緩慢的 `az` 權杖要求超出了
  azd 的短登入逾時時間。我們改用 Python SDK 建立相同版本的代理程式，
  (`agents.create_version` 使用相同的模型、指示、問候語和工具)。如果看到此錯誤，
  請先預熱 `az account get-access-token`，然後重試。本課程未確認 azd 能否順利完成部署。
- **`--text "What should I do on day two?"`**: 問候語以音訊形式播放 (約 9 秒)代理程式呼叫了
  `get_onboarding_checklist` 並使用 `{"day": 2}`讀出三個項目，並串流播放約 14 秒的音訊
  並附有逐字稿。包含工具呼叫在內，首次音訊時間為 0.78 秒。約有 120 個事件，主要是
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 和 `response.output_item.added`。服務回報本輪費用約為
  0.013 美元 (（估算值）。).
- **`--wav`** 使用 24 kHz 單聲道檔案即時串流：代理程式回覆並呼叫工具
  (首次音訊於 1.5 秒後播放)，但用戶端印出了 `Heard: (nothing)`，因此這次沒有收到輸入逐字稿
  。請勿假定系統已確認您自己說話內容的逐字稿。
- 清理：代理程式已使用 force 刪除，之後列出清單時也確認沒有剩餘項目。

## 來源

- [快速入門：建立語音提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry 中的代理程式 (語音代理程式、正式推出與預覽功能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [部署託管語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [語音提示代理程式的定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [支援的區域與限制](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [模型淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 後續步驟

- 返回 [第 2 課：建置代理程式](../lesson-2-agent-development/README.md).
- 接著， [第 12 課：監控正式環境中的代理程式](../lesson-12-production-monitoring/README.md)。語音
  連線延遲等圖表需要使用 Application Insights。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->