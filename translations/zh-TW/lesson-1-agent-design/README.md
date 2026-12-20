# 課程 1：AI Agent 設計

在本課程中，你將為一位剛入職的開發人員設計助理。你會選擇 Agent 類型、決定由誰負責專家之間的路由，並將每項新人訓練任務配對到所需的工具和資料。

> **開始課程之前.** 第一課是概念介紹——沒有程式碼需要執行。
> 從 [課程 2](../lesson-2-agent-development/README.md) 開始，你需要：一個 **Azure
> 訂用帳戶<strong> 並可存取 </strong>Microsoft Foundry**, 已部署的 **`gpt-5.1` 模型**
> (`gpt-5-codex` 以執行程式碼相關任務), **Python 3.12+**, 以及 **Azure CLI**
> (`az login`)。完整 [需求項目](../README.md#what-you-need) 和連結請參閱課程 README 中的
> 清單。

## 什麼是 AI Agent？

![什麼是 AI Agent？](../../../translated_images/zh-TW/what-are-ai-agents.47a544a1d03481ab.webp)

Agent 會運用模型和指示來決定如何執行任務。例如，當新進員工問「誰是我的團隊主管？」時，員工 Agent 應該查詢答案，而不是猜測。

- **模型和指示:** 模型會解讀請求；指示則說明它的工作，以及何時應查詢名錄。
- **工具:** 工具可讓 Agent 執行模型本身無法完成的動作，例如搜尋檔案或透過 API 查詢尚未處理的問題。
- **對話狀態:** 狀態會在不同輪次之間保留上下文。若要在不同對話之間記住資訊，就必須明確設計儲存和擷取機制；這不會自動發生。

## 選擇 Agent 類型

選擇工具之前，先決定你需要自行負責多少 Agent。Microsoft 會依各平台說明 Agent
類型，因此 Foundry prompt Agent 和 Microsoft 365 宣告式 Agent
並非可以互換的名稱。先從以下生產環境問題著手： **由誰負責協調流程
和執行階段——Microsoft 還是你?** 協調流程是指選擇下一個模型呼叫、
工具、專家或核准步驟的邏輯。託管並不一定表示 Microsoft 負責這項
邏輯：託管 Agent 會在 Foundry 管理的基礎結構上執行你的程式碼。

### 從平台和責任界線著手

使用這份概覽，依照你的新人訓練情境選擇適當的控制程度，而不是
預設選擇最具彈性的選項。

| 平台和選項 | 你需要提供的項目 | 由誰負責協調流程和執行？ | 適用情境 |
|---|---|---|---|
| **Foundry Agent Service：prompt Agent** | 模型、指示和支援的工具，儲存為有版本控制的設定 | Foundry 會執行 Agent，並協調模型和工具；你透過 Responses API 呼叫它 | 指示和支援的工具足以完成任務，不需要自訂執行階段程式碼 |
| **Foundry Agent Service：語音型 prompt Agent** | 語音 Agent 的設定 | Foundry 負責管理協調流程；用戶端透過 Voice Live 連線 | 你需要即時語音互動，但不想自行託管語音協調流程 |
| **Foundry Agent Service：託管 Agent** | 你的程式碼和架構，封裝為容器 | 你負責應用程式邏輯；Foundry 提供端點、身分識別、擴縮、工作階段和可觀測性 | 你需要自訂協調流程、中介軟體、狀態、分支、人為核准或多 Agent 流程 |
| **Microsoft 365 Copilot：宣告式 Agent** | 指示、知識和動作 | Copilot 提供協調器和模型，不需要額外託管引擎 | 你想在 Copilot 現有的協調流程和 Microsoft 365 控制項內擴充功能 |
| **Microsoft 365 Copilot：自訂引擎 Agent** | 你的模型和協調流程 | 你負責引擎，並在 Microsoft 365 以外安排託管 | 你需要複雜或自主的工作流程，或 Agent 對 Agent 協作 |

本課程使用 **Microsoft Foundry**. 託管 Agent 可使用 Microsoft Agent Framework、
LangGraph、OpenAI Agents SDK 或其他架構；容器是部署界線，
並非必須使用特定協調流程程式庫。託管 Agent 的長時間執行復原能力已於
正式推出，日期為 **2026 年 10 月 28 日**. 不過，這項推出不代表每個
應用程式都會自動具備復原能力：請在設計中納入復原和重複動作處理機制。

直接呼叫 **Responses API** 是另一種選擇，適用於由你的應用程式負責
定義，且不需要已儲存 Agent 資源的情況。請勿將此模式與部署有版本控制的
prompt Agent 或託管應用程式混淆。Foundry 宣告式工作流程的 (預覽版) 已停止提供
，日期為 **2026 年 12 月 1 日**; 對於新的自訂工作流程，請在託管 Agent 中使用程式碼型協調流程和 Microsoft
Agent Framework。

### 將 Microsoft Copilot harness 視為執行階段選擇

Microsoft Copilot harness **會提供由 Microsoft 管理的 Agent 循環。它會隨著** 工作進展選擇步驟、
呼叫工具、套用可重複使用的技能、在沙箱中處理檔案，並將範圍明確的工作
委派給內建子 Agent。它不是第四種 Foundry Agent 類型。

在 Foundry 中，harness 已進入 **公開預覽，日期為 2026 年 10 月 28 日**. 如果你要選擇的
**prompt Agent** 需要執行多步驟工具、技能、檔案或命令操作，但你不想讓
團隊負責操作循環，則可選用此功能。此資源仍是透過專屬 Responses API 端點呼叫的
prompt Agent。其功能包括檔案系統、shell、網頁擷取和子 Agent
工具、以資料夾封裝的技能 `SKILL.md` 以及相容的 MCP 工具。每個對話都有
獨立的沙箱工作區。

> **重點:** 在 Foundry 中，只有在建立 Agent 時 **(預覽版)** 才可選擇 Microsoft Copilot harness；
> 不支援切換現有 Agent。此執行階段不支援自備模型。Microsoft 不建議在生產工作負載中使用此預覽版。
> 比較

中兩種執行階段 [已儲存 Agent 實驗室](../lesson-2-agent-development/saved-agents/README.md):
先向預設 prompt Agent 要求一份清單，再請 harness 儲存清單，並在下一輪讀取。

Copilot Studio 除了提供標準 harness，也提供 Microsoft Copilot harness。
自然語言撰寫 **(預覽版)** 取代明確的主題撰寫；技能取代
prompt 工具，而 hooks 則取代主題來處理生命週期行為。此功能包含原生 Code
Interpreter 和記憶體 **(預覽版)**, 並採用依使用量計費的方式，使用 **Copilot Credits**.
Studio 的升級 **(預覽版)** 可從標準 Agent 建立新的 harness Agent；請勿
假設 Foundry 的選擇限制在所有平台上都完全相同。

### 將生產環境決策分開考量

如果 Microsoft 管理的循環已足以支援所需行為，就選擇此方式。若你需要自行負責架構、
協調流程、中介軟體、相依性或程序模型，則選擇託管 Agent。
無論採用哪種方式，部署前都應檢視身分識別、工具權限、核准界線、追蹤和成本。
受管理的執行階段不會免除你對工具行為所負的責任。

對 Microsoft 365 使用者而言，宣告式 Agent 會沿用 Microsoft 365 的安全性、合規性和
負責任 AI 控制項。自訂引擎 Agent 雖然讓你擁有控制權，但引擎的安全性
和合規責任也由你承擔。Foundry Agent 也可以發佈到 Microsoft
Teams 和 Microsoft 365 Copilot：使用者在哪裡與 Agent 互動，不會決定誰負責其引擎。

> **重點:** 希望由 Microsoft 執行決策循環？請選擇宣告式 Agent 或 Foundry
> prompt Agent；只有在接受其 **(預覽版)** 條款後，才考慮在 Foundry 中使用 Copilot harness。需要自行負責這項
> 循環？請選擇自訂引擎 Agent 或 Foundry 託管 Agent。

### 本課程為何使用託管 Agent

你的開發人員新人訓練 Agent 涵蓋 <strong>員工搜尋</strong>, <strong>任務推薦</strong> 以及
<strong>程式碼助理</strong> 等職責。Microsoft Agent Framework 讓你負責其路由、
交接和多 Agent 協調流程，而不必依賴固定的受管理循環。 **因此
課程 4 會部署託管 Agent.** 此部署刻意從一個使用工具的 Agent 開始，負責員工搜尋、學習和程式設計，而非完整的專家工作流程；課程 2–3
將介紹交接，課程 7 則會加入網路連線的對等 Agent。託管 Agent 保留了轉向自訂
協調流程的路徑，同時不必要求你自行管理託管基礎結構。
。

## 我們的 AI Agent 使用案例

![我們要打造什麼？](../../../translated_images/zh-TW/what-are-we-building.1ff3b9a752eb8570.webp)

在本課程中，我們將建置一個 AI Agent 應用程式，協助新進開發人員融入我們的 AI Agent 開發團隊!

開始開發之前，建立成功的 AI Agent 應用程式的第一步，是明確定義我們預期使用者如何與 AI Agent 互動的情境。

此應用程式將涵蓋以下情境：

**情境 1**:  新進員工加入組織，想進一步了解所屬團隊，以及如何與團隊成員聯繫。

**情境 2:** 新進員工想知道最適合從哪項任務開始著手。

**情境 3:** 新進員工想蒐集學習資源和程式碼範例，以協助自己開始完成這項任務。

## 找出工具和服務

現在我們已建立這些情境，下一步是將它們對應到 AI Agent 完成任務所需的工具和服務。

這個流程屬於上下文工程，因為我們將著重確保 AI Agent 在適當的時間取得適當的上下文，以完成任務。

讓我們逐一檢視各個情境，並透過列出每個 Agent 的任務、工具和預期成果，做好 Agent 設計。

![Agent 設計](../../../translated_images/zh-TW/agent-design.07edb7ae37f47803.webp)

### 情境 1－員工搜尋 Agent

<strong>任務</strong> -   回答組織內員工相關問題，例如到職日期、目前團隊、地點和上一個職位。

<strong>工具</strong> - 目前員工名單和組織圖資料存放區

<strong>成果</strong> - 能從資料存放區擷取資訊，回答一般組織問題和員工相關的特定問題。

### 情境 2－任務推薦 Agent

<strong>任務</strong> - 根據新進員工的開發經驗，提出 1 到 3 個適合他們處理的問題。

<strong>工具</strong> - GitHub MCP Server，用來取得未處理的問題並建立開發人員檔案

<strong>成果</strong> - 將開發人員近期可見的提交內容，與其指定儲存庫中的未處理問題相配對。如果可用記錄太少而無法提出建議，請說明缺少哪些資訊。

### 情境 3－程式碼助理 Agent

<strong>任務</strong> - 根據「任務推薦」Agent 建議的未處理問題，進行研究並提供資源、產生程式碼片段，協助員工。

<strong>工具</strong> - 使用 Microsoft Learn MCP 尋找資源；使用程式碼模型產生自訂程式碼片段。

<strong>成果</strong> - 如果你要求額外的程式設計協助，工作流程會使用 Microsoft Learn MCP
尋找資源，然後將工作交給 Coding Agent，產生程式碼片段並提供說明。
隨附的程式碼範例會使用模型產生程式碼；不會在 Code
Interpreter 中執行該程式碼。

## 規劃 Agent 應用程式架構

現在我們已定義每個 Agent，接著建立架構圖，以協助了解各 Agent 如何依任務需求協同或分別運作：

![Agent 架構](../../../translated_images/zh-TW/agent-architecture.4fd5efa371e77a3c.webp)

在課程 2 中，GitHub 任務推薦器會獨立執行。如果你想取得研究或撰寫程式碼方面的協助，可以將建議的問題複製到新人訓練工作流程中。工作流程本身會在員工、學習和程式設計專家之間進行路由。

## 下一步

現在我們已設計每個 Agent 和 Agent 系統，接著進入下一課，開發這些 Agent。!

## 資源

- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的 prompt Agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [搭配 prompt Agent 使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與託管 Agent 復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 支援的 Copilot Studio Agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式 Agent 和自訂引擎 Agent](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry 宣告式工作流程停止提供及移轉](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [長時間執行託管 Agent 的復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**下一步:** [課程 2 — Agent 開發](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->