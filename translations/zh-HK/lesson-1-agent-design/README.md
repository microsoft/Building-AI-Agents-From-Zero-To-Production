# 第 1 課：AI 代理程式設計

在本課中，你會為一位入職第一週的開發人員設計助理。你會選擇代理程式類型、決定由誰負責專家之間的路由，並將每項入職任務配對至所需的工具和資料。

> **開始課程之前.** 第一課是概念介紹 — 不需要執行任何程式碼。
> 由 [第 2 課](../lesson-2-agent-development/README.md) 開始，你需要：一個 **Azure
> 訂用帳戶<strong> ，並可使用 </strong>Microsoft Foundry**, 已部署的 **`gpt-5.1` 模型**
> (`gpt-5-codex` 以執行編碼任務), **Python 3.12+**, 以及 **Azure CLI**
> (`az login`)。完整的 [所需項目](../README.md#what-you-need) 清單和連結請參閱課程 README。
> 。

## 甚麼是 AI 代理程式？

![甚麼是 AI 代理程式？](../../../translated_images/zh-HK/what-are-ai-agents.47a544a1d03481ab.webp)

代理程式會使用模型和指示，決定如何執行任務。例如，當新員工問「誰是我團隊的主管？」時，員工代理程式應該查找答案，而不是猜測。

- **模型和指示:** 模型會解讀要求；其指示會說明它的工作，以及何時應查閱通訊錄。
- **工具:** 工具讓代理程式可以執行模型以外的操作，例如搜尋檔案，或透過 API 查詢尚未處理的問題。
- **對話狀態:** 狀態會在不同對話輪次之間保留上下文。要在不同對話之間記住資料，必須明確設計儲存和擷取方式；這不會自動發生。

## 選擇代理程式類型

選擇工具之前，先決定你需要自行負責代理程式的哪些部分。Microsoft 會在各個平台中說明代理程式
類型，因此 Foundry 提示代理程式與 Microsoft 365 宣告式代理程式
並非可以互換的名稱。先從這個生產環境問題開始： **由誰負責協調流程
和執行階段 — Microsoft 還是你?** 協調流程是指選擇下一個模型呼叫、
工具、專家或審批步驟的邏輯。由託管服務提供服務，不一定代表 Microsoft 負責這些
邏輯：託管代理程式會在 Foundry 管理的基礎結構上執行你的程式碼。

### 先考慮平台和責任界線

使用此概覽，按照你的入職情境選擇所需的控制程度，而不要
預設選擇最靈活的方案。

| 平台和選項 | 你需要提供的內容 | 由誰負責協調流程和執行？ | 適用情況 |
|---|---|---|---|
| **Foundry Agent Service：提示代理程式** | 模型、指示和支援的工具，並以版本化設定儲存 | Foundry 會執行代理程式並協調其模型和工具；你透過 Responses API 呼叫它 | 指示和支援的工具已足以完成任務，不需要自訂執行階段程式碼 |
| **Foundry Agent Service：語音提示代理程式** | 語音代理程式的設定 | Foundry 負責管理協調流程；用戶端透過 Voice Live 連線 | 你需要即時語音互動，但不想自行託管語音協調流程 |
| **Foundry Agent Service：託管代理程式** | 你的程式碼和架構，並封裝為容器 | 你負責應用程式邏輯；Foundry 提供端點、身分識別、擴縮、工作階段和可觀測性 | 你需要自訂協調流程、中介軟件、狀態、分支、人手審批或多代理程式流程 |
| **Microsoft 365 Copilot：宣告式代理程式** | 指示、知識和動作 | Copilot 提供其協調器和模型，無需額外託管引擎 | 你想在 Copilot 現有的協調流程和 Microsoft 365 控制項內擴充功能 |
| **Microsoft 365 Copilot：自訂引擎代理程式** | 你的模型和協調流程 | 你負責管理引擎，並在 Microsoft 365 以外安排託管服務 | 你需要複雜或自主的工作流程，或代理程式之間的協作 |

本課程使用 **Microsoft Foundry**. 託管代理程式可使用 Microsoft Agent Framework、
LangGraph、OpenAI Agents SDK 或其他架構；容器是部署界線，
而不是必須使用某個特定協調流程程式庫。託管代理程式的長時間執行復原功能已於
正式推出，日期為 **2026 年 10 月 28 日**. 這項功能推出並不代表每個
應用程式都會自動具備復原能力：請在設計中處理復原和重複操作。

直接呼叫 **Responses API** 是另一個選項，適用於由你的應用程式負責代理程式
定義，而且不需要已儲存的代理程式資源。不要將這種模式與部署
版本化提示代理程式或託管應用程式混淆。Foundry 宣告式工作流程的 (預覽) 已停止提供
，自 **2026 年 12 月 1 日**; 起，新自訂工作流程請使用以程式碼為本的協調流程，並在託管代理程式中採用 Microsoft
Agent Framework。

### 將 Microsoft Copilot harness 視為執行階段選擇

Microsoft Copilot **harness** 提供由 Microsoft 管理的代理程式循環。它會隨着
工作進度選擇步驟、呼叫工具、套用可重用技能、在沙盒中處理檔案，並
將有明確界限的工作交給內置子代理程式。它並不是第四種 Foundry 代理程式類型。

在 Foundry 中，harness 於 **2026 年 10 月 28 日進入公開預覽**. 如要選擇
<strong>提示代理程式</strong> ，以便執行多步驟工具、技能、檔案或命令操作，而不必由你的
團隊管理代理程式循環，便可選用此功能。該資源仍然是提示代理程式，透過其專用的
Responses API 端點呼叫。其功能包括檔案系統、shell、網頁擷取和子代理程式
工具、以 `SKILL.md` 資料夾封裝的技能，以及相容的 MCP 工具。每個對話都會使用
獨立的沙盒工作區。

> **重點:** 在 Foundry 中，只有在建立代理程式時 **(預覽)** 才可選擇 Microsoft Copilot harness；
> 不支援切換現有代理程式。此執行階段不支援自帶模型。Microsoft 不建議在生產工作負載中使用此預覽功能。
> 。

在 [已儲存代理程式實驗室](../lesson-2-agent-development/saved-agents/README.md):
比較兩種執行階段：先向預設提示代理程式索取清單，再要求 harness 儲存清單，並在下一輪讀取清單。

Copilot Studio 亦在其標準 harness 之外提供 Microsoft Copilot harness。
自然語言編寫 **(預覽)** 取代明確的主題編寫；技能取代
提示工具，而 hooks 取代主題以處理生命週期行為。它包含原生 Code
Interpreter 和記憶體 **(預覽)**, ，並按使用量收費，費用以 **Copilot Credits**.
計算。Studio 的升級 **(預覽)** 可從標準代理程式建立新的 harness 代理程式；不要
假設 Foundry 的選擇限制在所有平台上都完全相同。

### 將生產環境的決策分開考慮

支援的行為已足夠時，選擇由 Microsoft 管理的循環。需要自行負責架構、協調流程、中介軟件、相依項目或
程序模型時，則選擇託管代理程式。
無論選擇哪種方式，部署前都要檢查身分識別、工具權限、審批界線、追蹤和成本。
託管執行階段並不會免除你對工具操作的責任。

對 Microsoft 365 使用者而言，宣告式代理程式會沿用 Microsoft 365 的安全性、合規性和
負責任 AI 控制項。自訂引擎代理程式讓你掌握控制權，但引擎的安全性
和合規責任仍由你承擔。Foundry 代理程式亦可發佈至 Microsoft
Teams 和 Microsoft 365 Copilot：使用者在哪裏與代理程式互動，不會決定由誰負責其引擎。

> **重點:** 想由 Microsoft 執行決策循環？請選擇宣告式代理程式或 Foundry
> 提示代理程式；在 Foundry 中，可在接受 **(預覽)** 條款後考慮使用 Copilot harness
> 。需要自行負責該循環？請選擇自訂引擎代理程式或 Foundry 託管代理程式。

### 本課程為何使用託管代理程式

你的開發人員入職代理程式涵蓋 <strong>員工搜尋</strong>, <strong>任務建議</strong> 和
<strong>程式碼助理</strong> 等職責。Microsoft Agent Framework 讓你自行負責它們的路由、
交接和多代理程式協調流程，而不必依賴固定的受管理循環。 **因此
第 4 課會部署託管代理程式.** 該部署刻意先從一個使用工具的代理程式開始，負責員工搜尋、學習和編碼，而非完整的專家工作流程；第 2 至 3 課
會教授交接，第 7 課則會加入網絡互連的同級代理程式。託管代理程式保留了日後採用自訂
協調流程的途徑，亦無需你自行管理託管基礎結構。
。

## 我們的 AI 代理程式使用案例

![我們要建構甚麼？](../../../translated_images/zh-HK/what-are-we-building.1ff3b9a752eb8570.webp)

在本課程中，我們將建構一個 AI 代理程式應用程式，協助新開發人員加入我們的 AI 代理程式開發團隊!

在開始任何開發工作之前，建立成功的 AI 代理程式應用程式的第一步，是清楚界定我們預期使用者如何使用 AI 代理程式。

在這個應用程式中，我們會處理以下情境：

**情境 1**:  一位新員工加入我們的機構，並想進一步了解所加入的團隊，以及如何與團隊聯絡。

**情境 2:** 一位新員工想知道最適合開始處理的首項任務是甚麼。

**情境 3:** 一位新員工想收集學習資源和程式碼範例，協助自己開始完成這項任務。

## 識別工具和服務

現在我們已建立這些情境，下一步是將它們對應至 AI 代理程式完成任務所需的工具和服務。

這個程序屬於上下文工程，因為我們會着重確保 AI 代理程式在適當時機取得適當上下文，以完成任務。

讓我們逐一處理各個情境，並透過列出每個代理程式的任務、工具和預期成果，做好代理程式設計。

![代理程式設計](../../../translated_images/zh-HK/agent-design.07edb7ae37f47803.webp)

### 情境 1 - 員工搜尋代理程式

<strong>任務</strong> -   回答有關機構員工的問題，例如入職日期、現時團隊、地點和上一個職位。

<strong>工具</strong> - 目前員工名單和組織架構圖的資料存放區

<strong>成果</strong> - 能夠從資料存放區擷取資料，回答一般組織問題及有關個別員工的具體問題。

### 情境 2 - 任務建議代理程式

<strong>任務</strong> - 根據新員工的開發經驗，提出 1 至 3 個新員工可以處理的問題。

<strong>工具</strong> - GitHub MCP Server，用於取得未處理問題並建立開發人員檔案

<strong>成果</strong> - 將開發人員近期可見的提交紀錄，與他們指定儲存庫中的未處理問題配對。如果可用的歷史紀錄太短，無法作出建議，便說明缺少甚麼資料。

### 情境 3 - 程式碼助理代理程式

<strong>任務</strong> - 根據「任務建議」代理程式推薦的未處理問題，進行研究、提供資源並產生程式碼片段，協助員工。

<strong>工具</strong> - Microsoft Learn MCP，用於尋找資源；編碼模型，用於產生自訂程式碼片段。

<strong>成果</strong> - 如果你要求進一步的編碼協助，工作流程會使用 Microsoft Learn MCP
尋找資源，然後將工作交給編碼代理程式，產生附有解釋的程式碼片段。
隨附的編碼範例會使用模型產生程式碼；它不會在 Code
Interpreter 中執行該程式碼。

## 設計我們的代理程式應用程式架構

現在我們已界定每個代理程式，接着建立一張架構圖，幫助我們了解各代理程式如何根據任務互相協作或獨立運作：

![代理程式架構](../../../translated_images/zh-HK/agent-architecture.4fd5efa371e77a3c.webp)

在第 2 課中，GitHub 任務建議器會獨立運作。如要研究或編寫建議的問題，可將它複製到入職工作流程中。工作流程本身會在員工、學習和編碼專家之間進行路由。

## 下一步

現在我們已設計每個代理程式和代理程式系統，接着前往下一課，開發這些代理程式!

## 資源

- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及託管代理程式復原功能](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio 代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式和自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry 宣告式工作流程的停止提供及遷移](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [長時間執行的託管代理程式復原功能](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**下一步:** [第 2 課 — 代理程式開發](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->