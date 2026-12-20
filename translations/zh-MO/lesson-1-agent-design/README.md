# 第 1 課：AI 代理程式設計

在本課中，你將為一位剛入職的開發人員設計一個助理。你會選擇代理程式類型、決定由誰負責專家之間的路由，並為每項入職任務配對所需的工具和資料。

> **開始課程之前.** 第一課是概念介紹，無需執行任何程式碼。
> 由 [第 2 課](../lesson-2-agent-development/README.md) 起，你將需要：一個 **Azure
> 訂閱<strong> ，並可存取 </strong>Microsoft Foundry**, 一個已部署的 **`gpt-5.1` 模型**
> (`gpt-5-codex` 以完成編碼任務), **Python 3.12+**, 以及 **Azure CLI**
> (`az login`)。請參閱課程 README 中的 [所需項目](../README.md#what-you-need) ，查看完整
> 清單及連結。

## 甚麼是 AI 代理程式？

![甚麼是 AI 代理程式？](../../../translated_images/zh-MO/what-are-ai-agents.47a544a1d03481ab.webp)

代理程式會使用模型和指示，決定如何執行任務。例如，當新員工詢問「誰負責管理我的團隊？」時，員工代理程式應查找答案，而不是猜測。

- **模型和指示:** 模型會解讀要求；其指示會說明它的工作，以及何時應查閱通訊錄。
- **工具:** 工具可讓代理程式在模型以外執行操作，例如搜尋檔案，或透過 API 查詢尚未處理的問題。
- **對話狀態:** 狀態會在不同回合之間保留上下文。要在不同對話之間記住資訊，必須明確設計儲存及擷取方式；這不會自動發生。

## 選擇代理程式類型

在選擇工具之前，先決定你需要自行負責代理程式的哪些部分。Microsoft 會在各個平台中描述代理程式
類型，因此 Foundry 提示代理程式與 Microsoft 365 宣告式代理程式
並非可以互換的名稱。請先考慮這個關於正式環境的問題： **由誰負責編排
及執行階段——Microsoft 還是你?** 編排是指決定下一個模型呼叫、
工具、專家或核准步驟的邏輯。託管不一定代表 Microsoft 負責這些
邏輯：託管代理程式會在 Foundry 管理的基礎結構上執行你的程式碼。

### 從平台和負責範圍開始

使用此概覽，根據你的入職情境選擇所需的控制程度，而不是
預設選擇最具彈性的選項。

| 平台和選項 | 你需要提供的內容 | 由誰負責編排和執行？ | 適用情況 |
|---|---|---|---|
| **Foundry Agent Service：提示代理程式** | 模型、指示及支援的工具，儲存為有版本控制的設定 | Foundry 會執行代理程式並協調其模型和工具；你透過 Responses API 呼叫它 | 指示和支援的工具已足以完成任務，無需自訂執行階段程式碼 |
| **Foundry Agent Service：語音提示代理程式** | 語音代理程式的設定 | Foundry 負責管理編排；用戶端透過 Voice Live 連線 | 你需要即時語音互動，但不想自行託管語音編排 |
| **Foundry Agent Service：託管代理程式** | 你的程式碼和架構，封裝為容器 | 你負責應用程式邏輯；Foundry 提供端點、身分識別、擴展、工作階段及可觀測性 | 你需要自訂編排、中介軟件、狀態、分支、人工作業核准或多代理程式流程 |
| **Microsoft 365 Copilot：宣告式代理程式** | 指示、知識及動作 | Copilot 提供其協調器和模型，無需額外託管引擎 | 你希望在 Copilot 既有的編排及 Microsoft 365 控制機制內擴充 Copilot |
| **Microsoft 365 Copilot：自訂引擎代理程式** | 你的模型和編排 | 你負責引擎，並安排在 Microsoft 365 以外託管 | 你需要複雜或自主的工作流程，或代理程式之間的協作 |

本課程使用 **Microsoft Foundry**. 託管代理程式可使用 Microsoft Agent Framework、
LangGraph、OpenAI Agents SDK 或其他架構；容器是部署邊界，
並不要求使用特定的編排程式庫。託管代理程式的長時間執行復原能力已於
正式推出，日期為 **2026 年 10 月 28 日**. 但這不代表每個
應用程式都會自動具備復原能力：請在設計中處理復原及重複操作。

直接呼叫 **Responses API** 是另一個選項，適用於由你的應用程式負責
定義且不需要已儲存代理程式資源的情況。不要將此模式與部署有版本控制的
提示代理程式或託管應用程式混為一談。Foundry 宣告式工作流程的 (預覽版) 已退役
，於 **2026 年 12 月 1 日**; 起不再適用於新的自訂工作流程；請在託管代理程式中使用 Microsoft
Agent Framework 進行程式碼編排。

### 將 Microsoft Copilot harness 視為執行階段選項

Microsoft Copilot harness **會提供由 Microsoft 管理的代理程式循環。它會隨著** 工作進展選擇步驟、呼叫工具、套用可重複使用的技能、在沙盒中處理檔案，並
將範圍明確的工作委派給內建子代理程式。它並不是第四種 Foundry 代理程式類型。
在 Foundry 中，此 harness 於

2026 年 10 月 28 日進入公開預覽 **。如果你需要**. 提示代理程式
**執行多步驟的工具、技能、檔案或命令操作，但不想由你的** 團隊負責執行該循環，可選用此方案。此資源仍是提示代理程式，透過專屬的
Responses API 端點呼叫。其功能包括檔案系統、shell、網頁擷取及子代理程式
工具、封裝於
資料夾中的技能，以及相容的 MCP 工具。每個對話都有 `SKILL.md` 獨立的沙盒工作區。
獨立的沙盒工作區。

> **要點:** 在 Foundry 中，只有在 **(預覽)** 建立代理程式時
> 才可選用 Microsoft Copilot harness；不支援切換現有代理程式。此執行階段
> 不支援自備模型。Microsoft 不建議在正式環境工作負載中使用此預覽版。

請先在 [已儲存代理程式實驗](../lesson-2-agent-development/saved-agents/README.md):
中比較兩種執行階段：先向預設提示代理程式索取檢查清單，再要求 harness 儲存清單，並在下一回合讀取。

Copilot Studio 亦提供 Microsoft Copilot harness，與其標準 harness 並列。
自然語言撰寫功能 **(預覽版)** 取代了明確的主題撰寫；技能取代
提示工具，而 hooks 則取代主題以處理生命週期行為。它內建 Code
Interpreter 和記憶體 **(預覽版)**, ，並按用量收費，使用 **Copilot Credits**.
。Studio 的升級 **(預覽版)** 可從標準代理程式建立新的 harness 代理程式；不要
假設 Foundry 的選擇限制在不同平台上完全相同。

### 將正式環境決策分開處理

如果 Microsoft 管理的循環已足以提供所需行為，便選用該方案。若你需要自行負責架構、
編排、中介軟件、相依項目或處理程序模型，則選用託管代理程式。
無論選擇哪種方案，部署前都要檢視身分識別、工具權限、核准界線、追蹤及成本。
受管理的執行階段不會免除你對工具操作負責的義務。

對 Microsoft 365 使用者而言，宣告式代理程式沿用 Microsoft 365 的安全性、合規性及
負責任 AI 控制機制。自訂引擎代理程式讓你擁有控制權，但引擎的安全性
和合規責任仍由你承擔。Foundry 代理程式亦可發佈至 Microsoft
Teams 和 Microsoft 365 Copilot：使用者在哪裡接觸代理程式，並不會決定由誰負責其引擎。

> **要點:** 希望由 Microsoft 執行決策循環？請選擇宣告式代理程式或 Foundry
> 提示代理程式；亦可考慮 Copilot harness **(預覽版)** ，但僅限你接受其
> 預覽條款後在 Foundry 中使用。需要自行負責該循環？請選擇自訂引擎代理程式或 Foundry 託管代理程式。

### 本課程為何使用託管代理程式

你的開發人員入職代理程式涵蓋 <strong>員工搜尋</strong>, <strong>任務建議</strong> 和
<strong>程式碼助理</strong> 等職責。Microsoft Agent Framework 讓你自行負責路由、
交接及多代理程式編排，而無需依賴固定的受管理循環。 **這就是
第 4 課會部署託管代理程式的原因.** 該部署會刻意從一個可使用工具的代理程式開始，負責員工搜尋、學習及編碼，而不是完整的專家工作流程；第 2 至 3 課
會教授交接，第 7 課則會加入網絡互連的同級代理程式。託管代理程式保留了自訂
編排的發展路徑，同時無需你自行管理託管基礎結構。
我們的 AI 代理程式使用情境

## 我們要建構甚麼？

![本課程將建構一個 AI 代理程式應用程式，協助新開發人員加入我們的 AI 代理程式開發團隊](../../../translated_images/zh-MO/what-are-we-building.1ff3b9a752eb8570.webp)

在開始任何開發工作之前，建立成功的 AI 代理程式應用程式的第一步，是清楚界定我們預期使用者如何與 AI 代理程式互動。!

在此應用程式中，我們會採用以下情境：

情境 1

**新員工加入我們的機構，並想了解自己加入的團隊以及如何與團隊成員聯絡。**:  情境 2

**新員工想知道最適合從哪項任務開始著手。:** 情境 3

**新員工想收集學習資源和程式碼範例，以協助自己開始完成這項任務。:** 識別工具和服務

## 現在我們已建立這些情境，下一步是將其對應至 AI 代理程式完成任務所需的工具和服務。

此程序屬於上下文工程，因為我們會著重確保 AI 代理程式在適當時候取得適當的上下文，以完成任務。

讓我們逐一檢視各個情境，並透過列出每個代理程式的任務、工具及預期成果，做好代理程式設計。

代理程式設計

![情境 1 — 員工搜尋代理程式](../../../translated_images/zh-MO/agent-design.07edb7ae37f47803.webp)

### 任務

**- 回答有關機構員工的問題，例如入職日期、目前團隊、地點及上一個職位。** 工具

**- 現任員工名單和組織架構圖的資料存放區** 成果

**- 能夠從資料存放區擷取資訊，以回答一般的機構相關問題及有關員工的具體問題。** 情境 2 — 任務建議代理程式

### 任務

**- 根據新員工的開發經驗，提出 1 至 3 個新員工可以處理的問題。** 工具

**- GitHub MCP Server，用於取得尚未處理的問題並建立開發人員檔案** 成果

**- 將開發人員最近可見的提交內容，與他們指定儲存庫中的尚未處理問題配對。如果可用的歷史記錄太短，無法提出建議，便說明缺少甚麼資料。** 情境 3 — 程式碼助理代理程式

### 任務

**- 根據「任務建議」代理程式推薦的未處理問題，進行研究、提供資源並產生程式碼片段，以協助員工。** 工具

**- Microsoft Learn MCP 用於尋找資源；程式碼模型用於產生自訂程式碼片段。** 成果

**- 如果你要求額外的編碼協助，工作流程會使用 Microsoft Learn MCP** 尋找資源，然後轉交給編碼代理程式，以產生附有說明的程式碼片段。
提供的程式碼範例會使用模型產生程式碼；但不會在 Code
Interpreter 中執行該程式碼。
建構代理程式應用程式架構

## 現在我們已定義各個代理程式，接下來建立一張架構圖，協助我們了解各代理程式如何根據任務共同運作或各自運作：

代理程式架構

![在第 2 課中，GitHub 任務推薦工具會獨立運作。如果你想獲得研究或編碼方面的協助，可將推薦的問題複製到入職工作流程中。工作流程本身會在員工、學習及編碼專家之間進行路由。](../../../translated_images/zh-MO/agent-architecture.4fd5efa371e77a3c.webp)

下一步

## 現在我們已設計好各個代理程式及代理程式系統，接下來進入下一課，開發這些代理程式

資源!

## Foundry Agent Service 概覽

- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [在提示代理程式中使用 Microsoft Copilot harness](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [預覽版 (Microsoft Copilot harness 公告及託管代理程式復原能力)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支援的代理程式](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry 宣告式工作流程的退役及移轉](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [長時間執行的託管代理程式的復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [下一步](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**第 2 課 — 代理程式開發:** [第 2 課 — 代理程式開發](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->