# 課程 1：AI Agent 設計

在本課程中，你將為一位入職第一週的開發人員設計一個助理。你會選擇 Agent 類型、決定由誰負責專家之間的路由，並為每項入職任務配對所需的工具和資料。

> **開始課程之前.** 第一課是概念性課程——無須執行任何程式碼。
> 由 [第 2 課](../lesson-2-agent-development/README.md) 開始，你將需要：一個 **Azure
> 訂閱<strong> ，並可使用 </strong>Microsoft Foundry**, 一個已部署的 **`gpt-5.1` 模型**
> (`gpt-5-codex` 來處理編碼任務), **Python 3.12+**, 以及 **Azure CLI**
> (`az login`)。完整的要求 [請參閱 README 中的「所需項目」](../README.md#what-you-need) ，當中列有完整的
> 清單和連結。

## 甚麼是 AI Agent？

![甚麼是 AI Agent？](../../../translated_images/zh-MO/what-are-ai-agents.47a544a1d03481ab.webp)

Agent 會使用模型和指示來決定如何執行任務。例如，當新員工問「誰負責管理我的團隊？」時，員工 Agent 應查找答案，而不是猜測。

- **模型和指示:** 模型會解讀請求；指示則說明它的工作，以及何時應查閱員工名錄。
- **工具:** 工具讓 Agent 能夠執行模型以外的操作，例如搜尋檔案，或透過 API 查詢尚未處理的問題。
- **對話狀態:** 狀態會在不同回合之間保留上下文。若要在不同對話之間記住資訊，必須明確設計儲存和檢索方式；系統不會自動做到這一點。

## 選擇 Agent 類型

選擇工具之前，先決定你需要自行負責 Agent 的哪些部分。Microsoft 會根據各平台描述 Agent
類型，因此 Foundry 提示 Agent 和 Microsoft 365 宣告式 Agent
並非可以互換的名稱。先從以下生產環境問題開始： **由誰負責協調
及執行階段——Microsoft 還是你？?** 協調是指決定下一個模型呼叫、
工具、專家或核准步驟的邏輯。由服務代管並不一定代表 Microsoft 負責這套
邏輯：代管 Agent 會在 Foundry 管理的基礎架構上執行你的程式碼。

### 先考慮平台和責任界線

使用此概覽，按你的入職情境選擇所需的控制程度，而不是
預設選擇最具彈性的選項。

| 平台和選項 | 你需要提供甚麼 | 由誰負責協調和執行？ | 適用情況 |
|---|---|---|---|
| **Foundry Agent Service：提示 Agent** | 模型、指示和支援的工具，並以有版本控制的設定儲存 | Foundry 會執行 Agent，並協調其模型和工具；你透過 Responses API 呼叫它 | 指示和支援的工具足以完成任務，無須自訂執行階段程式碼 |
| **Foundry Agent Service：語音提示 Agent** | 語音 Agent 的設定 | Foundry 負責協調；用戶端透過 Voice Live 連線 | 你需要即時語音互動，但不想自行代管語音協調 |
| **Foundry Agent Service：代管 Agent** | 你的程式碼和架構，以容器封裝 | 你負責應用程式邏輯；Foundry 提供端點、身分識別、擴展、工作階段和可觀測性 | 你需要自訂協調、中介軟件、狀態、分支、人手核准或多 Agent 流程 |
| **Microsoft 365 Copilot：宣告式 Agent** | 指示、知識和動作 | Copilot 提供協調器和模型，無須額外代管引擎 | 你想在 Copilot 既有的協調和 Microsoft 365 控制範圍內擴充功能 |
| **Microsoft 365 Copilot：自訂引擎 Agent** | 你的模型和協調 | 你負責引擎，並安排在 Microsoft 365 以外代管 | 你需要複雜或自主工作流程，或 Agent 之間的協作 |

本課程使用 **Microsoft Foundry**. 代管 Agent 可使用 Microsoft Agent Framework、
LangGraph、OpenAI Agents SDK 或其他架構；容器是部署界線，
並不要求使用特定的協調程式庫。代管 Agent 的長時間執行韌性功能已於
正式推出，日期為 **2026 年 10 月 28 日**. 這項功能推出並不代表每個
應用程式都會自動具備韌性：請在設計中處理復原和重複動作。

直接呼叫 **Responses API** 也是另一種選擇，適用於由應用程式負責
定義，而且不需要已儲存的 Agent 資源。不要將這種模式與部署有版本控制的
提示 Agent 或代管應用程式混淆。Foundry 宣告式工作流程 (預覽版) 已停止提供
，日期為 **2026 年 12 月 1 日**; ；如要建立新的自訂工作流程，請在代管 Agent 中使用程式碼式協調和 Microsoft
Agent Framework。

### 將 Microsoft Copilot harness 視為執行階段選項

「 **Microsoft Copilot harness** 」提供由 Microsoft 管理的 Agent 迴圈。它會隨著
工作進展選擇步驟、呼叫工具、套用可重用技能、在沙盒中處理檔案，並
將範圍明確的工作委派給內建子 Agent。它不是第四種 Foundry Agent 類型。

在 Foundry 中，harness 於 **2026 年 10 月 28 日進入公開預覽**. 如需一個
**提示 Agent** 在無須團隊操作迴圈的情況下，執行多步驟工具、技能、檔案或命令工作，請選用此選項。你的
資源仍然是提示 Agent，並透過專屬的 Responses API 端點呼叫。其功能包括檔案系統、Shell、網頁擷取和子 Agent
工具、以資料夾封裝的技能，以及相容的 MCP 工具。每個對話都有
獨立的沙盒工作區。 `SKILL.md` 資料夾
。

> **重點:** 在 Foundry 中，只有在建立 Agent 時才選用 Microsoft Copilot harness **(預覽版)** ，而且僅限於
> 建立 Agent 時；不支援切換現有 Agent。此執行階段不支援自備模型。Microsoft 不建議在生產工作負載中使用此預覽版。
> 。

在 [已儲存的 Agent 實驗](../lesson-2-agent-development/saved-agents/README.md):
中比較兩種執行階段：先向預設提示 Agent 要求一份清單，再要求 harness 儲存清單，並在下一回合讀取。

Copilot Studio 亦提供 Microsoft Copilot harness，與標準 harness 並列。
自然語言撰寫 **(預覽版)** 取代明確撰寫主題的方式；技能取代
提示工具，而 hooks 則取代主題來處理生命週期行為。它包含原生程式碼
解譯器和記憶體 **(預覽版)**, ，並按使用量收費，使用 **Copilot Credits**.
。Studio 的升級 **(預覽版)** 可從標準 Agent 建立新的 harness Agent；不要
假設 Foundry 的選擇限制在不同平台上完全相同。

### 將生產環境決策分開考慮

支援的行為足夠時，選擇由 Microsoft 管理的迴圈。若需要自行負責架構、協調、中介軟件、相依項目或程序模型，
則選擇代管 Agent。
無論哪種情況，部署前都應檢視身分識別、工具權限、核准界線、追蹤和成本。
受管理的執行階段並不代表你無須為工具的行為負責。

對 Microsoft 365 使用者而言，宣告式 Agent 會沿用 Microsoft 365 的安全性、合規性和
負責任 AI 控制。自訂引擎 Agent 讓你掌握控制權，但引擎的安全性
和合規責任亦由你承擔。Foundry Agent 亦可發佈至 Microsoft
Teams 和 Microsoft 365 Copilot：使用者在哪裡接觸 Agent，並不決定由誰負責其引擎。

> **重點:** 想由 Microsoft 執行決策迴圈？請選擇宣告式 Agent 或 Foundry
> 提示 Agent；只有在接受其 **(預覽版)** 條款後，才考慮在 Foundry 使用 Copilot harness。若需要自行負責該迴圈，請選擇
> 自訂引擎 Agent 或 Foundry 代管 Agent。

### 本課程為何使用代管 Agent

你的開發人員入職 Agent 涵蓋 <strong>員工搜尋</strong>, <strong>任務建議</strong> 和
<strong>程式碼助理</strong> 等職責。Microsoft Agent Framework 讓你負責它們之間的路由、
交接和多 Agent 協調，而不必依賴固定的受管理迴圈。 **這就是
第 4 課部署代管 Agent 的原因.** 該部署會刻意從一個使用工具的 Agent 開始，負責員工搜尋、學習和編碼，並非完整的專家工作流程；第 2 至 3 課
會講解交接，第 7 課則會加入網絡對等 Agent。代管 Agent 保留了日後使用自訂
協調的途徑，同時無須你自行管理代管基礎架構。
。

## 我們的 AI Agent 使用情境

![我們要建立甚麼？](../../../translated_images/zh-MO/what-are-we-building.1ff3b9a752eb8570.webp)

在本課程中，我們會建立一個 AI Agent 應用程式，協助新開發人員加入我們的 AI Agent 開發團隊!

在開始開發之前，建立成功 AI Agent 應用程式的第一步，是明確界定我們預期使用者如何與 AI Agent 互動的情境。

對於此應用程式，我們會採用以下情境：

**情境 1**:  一位新員工加入我們的機構，想進一步了解自己加入的團隊，以及如何與團隊成員聯絡。

**情境 2:** 一位新員工想知道最適合開始處理的第一項任務是甚麼。

**情境 3:** 一位新員工想收集學習資源和程式碼範例，協助自己開始完成這項任務。

## 識別工具和服務

現在已訂定這些情境，下一步是將它們配對至 AI Agent 完成這些任務所需的工具和服務。

這個過程屬於上下文工程，因為我們會專注於確保 AI Agent 在適當時候取得適當上下文，以完成任務。

讓我們逐一處理這些情境，並以良好的 Agent 設計方式，列出每個 Agent 的任務、工具和預期成果。

![Agent 設計](../../../translated_images/zh-MO/agent-design.07edb7ae37f47803.webp)

### 情境 1 - 員工搜尋 Agent

<strong>任務</strong> -   回答機構內員工的相關問題，例如入職日期、目前團隊、所在地和上一個職位。

<strong>工具</strong> - 現任員工名單和組織架構圖資料庫

<strong>成果</strong> - 能夠從資料庫檢索資訊，以回答一般組織問題和有關員工的具體問題。

### 情境 2 - 任務建議 Agent

<strong>任務</strong> - 根據新員工的開發經驗，提出 1 至 3 項新員工可以處理的問題。

<strong>工具</strong> - GitHub MCP Server，用來取得未處理問題並建立開發人員檔案

<strong>成果</strong> - 將開發人員近期可見的提交記錄，配對至其指定儲存庫中的未處理問題。如果可用記錄太少，無法作出建議，便說明缺少哪些資料。

### 情境 3 - 程式碼助理 Agent

<strong>任務</strong> - 根據「任務建議」Agent 推薦的未處理問題，進行研究、提供資源並產生程式碼片段，協助員工。

<strong>工具</strong> - Microsoft Learn MCP，用來尋找資源；編碼模型，用來產生自訂程式碼片段。

<strong>成果</strong> - 如要求額外的編碼協助，工作流程會使用 Microsoft Learn MCP
尋找資源，然後交由編碼 Agent 產生程式碼片段並附上說明。
提供的編碼範例會使用模型產生程式碼，但不會在 Code Interpreter 中執行
該程式碼。

## 規劃 Agent 應用程式架構

現在已定義各個 Agent，讓我們建立一個架構圖，了解各個 Agent 如何因應任務協同運作或獨立運作：

![Agent 架構](../../../translated_images/zh-MO/agent-architecture.4fd5efa371e77a3c.webp)

在第 2 課中，GitHub 任務推薦器會獨立執行。如需研究或編寫程式碼，可將推薦的問題複製到入職工作流程中。工作流程本身會在員工、學習和編碼專家之間進行路由。

## 下一步

現在已設計好各個 Agent 和 Agent 系統，讓我們進入下一課，開發這些 Agent。!

## 資源

- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示 Agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示 Agent 中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及代管 Agent 韌性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驅動的 Copilot Studio Agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式 Agent 和自訂引擎 Agent](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry 宣告式工作流程的退役和移轉](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [長時間執行的代管 Agent 的韌性](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**下一步:** [第 2 課 — Agent 開發](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->