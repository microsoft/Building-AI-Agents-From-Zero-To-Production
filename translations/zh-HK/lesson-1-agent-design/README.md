# 課程 1：AI Agent 設計

在本課程中，你會為一位剛入職的開發人員設計一個助理。你會選擇 Agent 類型、決定由誰負責專家之間的路由，並為每項入職任務配對所需的工具和資料。

> **開始課程前.** 第一課是概念課，無須執行任何程式碼。
> 由 [課程 2](../lesson-2-agent-development/README.md) 開始，你需要：一個 **Azure
> 訂閱<strong> 並可使用 </strong>Microsoft Foundry**, 已部署的 **`gpt-5.1` 模型**
> (`gpt-5-codex` 以完成編碼任務), **Python 3.12+**, 以及 **Azure CLI**
> (`az login`)。完整 [所需項目](../README.md#what-you-need) 清單及連結請參閱課程 README。
> 清單及連結。

## 甚麼是 AI Agent？

![甚麼是 AI Agent？](../../../translated_images/zh-HK/what-are-ai-agents.47a544a1d03481ab.webp)

Agent 會使用模型和指示，決定如何執行任務。例如，當新員工問「誰負責管理我的團隊？」時，員工 Agent 應查找答案，而不是猜測。

- **模型和指示:** 模型會理解請求；指示則說明其職責，以及何時應查閱目錄。
- **工具:** 工具讓 Agent 可以執行模型以外的操作，例如搜尋檔案或透過 API 查詢未解決的問題。
- **對話狀態:** 狀態會在不同回合之間保留上下文。若要在不同對話之間記住資料，必須明確設計儲存和擷取方式；這不會自動發生。

## 選擇 Agent 類型

選擇工具之前，先決定你需要自行負責 Agent 的哪些部分。Microsoft 在各平台中描述了 Agent
類型，因此 Foundry prompt agent 和 Microsoft 365 declarative agent
並不是可以互換的名稱。請先考慮這個生產環境問題： **由誰負責協調
和執行階段——Microsoft 還是你?** 協調是指選擇下一個模型呼叫、
工具、專家或核准步驟的邏輯。由受管理的服務代管，不一定代表 Microsoft 負責這項
邏輯：代管 Agent 會在 Foundry 管理的基礎架構上執行你的程式碼。

### 先確定平台和責任界線

使用這個概覽，根據你的入職情境配對所需的控制程度，而不是
預設選擇最具彈性的選項。

| 平台和選項 | 你需要提供甚麼 | 由誰負責協調和執行？ | 適用情況 |
|---|---|---|---|
| **Foundry Agent Service：prompt agent** | 模型、指示和支援的工具，儲存為有版本的設定 | Foundry 會執行 Agent 並協調其模型和工具；你透過 Responses API 呼叫它 | 指示和支援的工具已足以完成任務，無須自訂執行階段程式碼 |
| **Foundry Agent Service：語音 prompt agent** | 語音 Agent 的設定 | Foundry 管理協調；用戶端透過 Voice Live 連線 | 你需要即時語音互動，但不想代管語音協調 |
| **Foundry Agent Service：代管 Agent** | 你的程式碼和框架，封裝為容器 | 你負責應用程式邏輯；Foundry 提供端點、身分識別、擴展、工作階段和可觀測性 | 你需要自訂協調、中介軟件、狀態、分支、人手核准或多 Agent 流程 |
| **Microsoft 365 Copilot：declarative agent** | 指示、知識和動作 | Copilot 提供協調器和模型，無須額外代管引擎 | 你想在 Copilot 既有的協調和 Microsoft 365 控制範圍內擴展功能 |
| **Microsoft 365 Copilot：custom engine agent** | 你的模型和協調 | 你負責引擎，並安排在 Microsoft 365 以外代管 | 你需要複雜或自主的工作流程，或 Agent 之間的協作 |

本課程使用 **Microsoft Foundry**. 代管 Agent 可使用 Microsoft Agent Framework、
LangGraph、OpenAI Agents SDK 或其他框架；容器是部署邊界，
並不代表必須使用某個特定的協調程式庫。代管 Agent 的長時間執行復原能力於
下列日期正式推出： **2026 年 10 月 28 日**. 這項功能推出後，並不代表每個
應用程式都會自動具備復原能力：請在設計中加入復原和重複操作處理。

直接呼叫 **Responses API** 亦是另一種選擇，適用於應用程式負責
定義，而且不需要已儲存的 Agent 資源。不要把這種模式與部署有版本的 prompt agent 或代管應用程式混淆。Foundry declarative workflows
預覽版 (已) 於
2026 年 12 月 1 日 **停止提供；如要建立新的自訂工作流程，請在代管 Agent 中使用以程式碼為基礎的協調方式，並採用 Microsoft**; Agent Framework。
。

### 將 Microsoft Copilot harness 視為執行階段選擇

Microsoft Copilot harness **會提供由 Microsoft 管理的 Agent 循環。它會在** 工作進行期間選擇步驟、呼叫工具、套用可重用技能、在沙盒中處理檔案，並
將有限範圍的工作委派給內置子 Agent。它並不是第四種 Foundry Agent 類型。
在 Foundry 中，harness 於

2026 年 10 月 28 日進入公開預覽 <strong>如要讓</strong>. prompt agent
**執行多步驟的工具、技能、檔案或命令操作，而團隊無須自行操作 Agent 循環，便可選用它。你的** 團隊無須自行操作 Agent 循環。該資源仍然是 prompt agent，透過專屬的 Agent
Responses API 端點呼叫。其功能包括檔案系統、Shell、網頁擷取和子 Agent
工具、以
資料夾封裝的技能，以及相容的 MCP 工具。每段對話都有 `SKILL.md` 獨立的沙盒工作區。
。

> **重點:** 在 Foundry 中，選擇 Microsoft Copilot harness **(預覽版)** 只適用於
> 建立 Agent 時；不支援切換現有 Agent。此執行階段不支援自備模型。Microsoft 不建議在生產工作負載中使用此預覽版。
> 。

在 [已儲存的 Agent 實驗室](../lesson-2-agent-development/saved-agents/README.md):
中比較兩種執行階段：先向預設 prompt agent 要求建立清單，再請 harness 儲存清單，並在下一回合讀取。

Copilot Studio 亦提供 Microsoft Copilot harness，與其標準 harness 並列。
自然語言編寫 **(預覽版)** 取代明確編寫主題；技能取代
prompt 工具，而 hooks 則取代用於生命週期行為的主題。它內置 Code
Interpreter 和記憶體 **(預覽版)**, ，並按用量收費，使用 **Copilot Credits**.
Studio 的升級 **(預覽版)** 可以從標準 Agent 建立新的 harness Agent；不要
假設 Foundry 的選擇限制在不同平台上也完全相同。

### 將生產環境決策分開考慮

支援的行為已足夠時，選擇由 Microsoft 管理的循環。需要自行負責框架、協調、中介軟件、相依項目或程序模型時，
則選擇代管 Agent。
無論選擇哪種方式，部署前都要檢視身分識別、工具權限、核准界線、追蹤和成本。
受管理的執行階段不會免除你對工具操作負責的義務。

對 Microsoft 365 使用者而言，declarative agent 會沿用 Microsoft 365 的安全性、合規性和
負責任 AI 控制。Custom engine agent 讓你擁有控制權，但引擎的安全性和合規性
責任仍由你承擔。Foundry Agent 亦可發佈至 Microsoft
Teams 和 Microsoft 365 Copilot：使用者在哪裏接觸 Agent，並不會決定由誰負責其引擎。

> **重點:** 想由 Microsoft 執行決策循環？請選擇 declarative agent 或 Foundry
> prompt agent；只有在接受其 **(預覽版)** 條款後，才考慮在 Foundry 使用 Copilot harness。需要自行負責決策循環？請選擇 custom engine agent 或 Foundry hosted agent。
> 。

### 本課程為何使用 hosted agent

你的 Developer Onboarding Agent 涵蓋 <strong>員工搜尋</strong>, <strong>任務建議</strong> 以及
<strong>程式碼助理</strong> 等職責。Microsoft Agent Framework 讓你自行負責它們之間的路由、
交接和多 Agent 協調，而毋須依賴固定的受管理循環。 **因此
課程 4 會部署 hosted agent.** 該部署會刻意先從一個使用工具的 Agent 開始，負責員工搜尋、學習和編碼，而不是完整的專家工作流程；課程 2 至 3
會教授交接，而課程 7 會加入網絡連接的同級 Agent。Hosted agent 保留了自訂協調的發展空間，
而無須你自行管理代管基礎架構。
。

## 我們的 AI Agent 使用案例

![我們要建構甚麼？](../../../translated_images/zh-HK/what-are-we-building.1ff3b9a752eb8570.webp)

本課程會建構一個 AI Agent 應用程式，協助新開發人員加入我們的 AI Agent 開發團隊!

在開始任何開發工作前，建立成功 AI Agent 應用程式的第一步，是清楚界定我們預期使用者如何與 AI Agent 互動的情境。

在此應用程式中，我們會處理以下情境：

**情境 1**:  新員工加入我們的機構，並想了解自己加入的團隊，以及如何與團隊聯絡。

**情境 2:** 新員工想知道最適合他們開始處理的第一項任務是甚麼。

**情境 3:** 新員工想收集學習資源和程式碼範例，協助自己開始完成這項任務。

## 識別工具和服務

現在我們已列出這些情境，下一步是將它們對應至 AI Agent 完成任務所需的工具和服務。

這個流程屬於上下文工程，因為我們會着重確保 AI Agent 在適當時候取得適當的上下文，以完成任務。

讓我們逐一處理各個情境，並透過列出每個 Agent 的任務、工具和預期成果，做好 Agent 設計。

![Agent 設計](../../../translated_images/zh-HK/agent-design.07edb7ae37f47803.webp)

### 情境 1 - 員工搜尋 Agent

<strong>任務</strong> - 回答有關機構員工的問題，例如入職日期、目前所屬團隊、地點和上一個職位。

<strong>工具</strong> - 現有員工名單和組織架構圖的資料存放區

<strong>成果</strong> - 能從資料存放區擷取資訊，以回答一般組織相關問題及有關個別員工的具體問題。

### 情境 2 - 任務建議 Agent

<strong>任務</strong> - 根據新員工的開發經驗，提出 1 至 3 個新員工可以處理的問題。

<strong>工具</strong> - GitHub MCP Server，用於取得未解決的問題並建立開發人員檔案

<strong>成果</strong> - 將開發人員近期可見的提交，配對至其指定儲存庫中的未解決問題。如果可用的歷史紀錄太短，無法作出建議，便說明缺少哪些資料。

### 情境 3 - 程式碼助理 Agent

<strong>任務</strong> - 根據「任務建議」Agent 推薦的未解決問題，進行研究、提供資源並產生程式碼片段，以協助員工。

<strong>工具</strong> - Microsoft Learn MCP，用於尋找資源；編碼模型，用於產生自訂程式碼片段。

<strong>成果</strong> - 如果你要求額外的編碼協助，工作流程會使用 Microsoft Learn MCP
尋找資源，然後將工作交接給 Coding Agent，產生附有說明的程式碼片段。
已提供的編碼範例會使用模型產生程式碼；它不會在 Code
Interpreter 中執行該程式碼。

## 設計 Agent 應用程式架構

現在我們已定義各個 Agent，讓我們建立一張架構圖，了解各 Agent 如何因應不同任務而協同或獨立運作：

![Agent 架構](../../../translated_images/zh-HK/agent-architecture.4fd5efa371e77a3c.webp)

在課程 2 中，GitHub 任務推薦器會獨立執行。如想取得研究或編碼方面的協助，可將推薦的問題複製到入職工作流程中。工作流程本身會在員工、學習和編碼專家之間進行路由。

## 下一步

現在我們已設計好各個 Agent 和 Agent 系統，接下來進入下一課，開發這些 Agent!

## 資源

- [Foundry Agent Service 概覽](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的 prompt agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在 prompt agent 中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及 hosted agent 復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 驅動的 Agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的 declarative agent 和 custom engine agent](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 的整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry declarative workflow 停用及遷移](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [長時間執行的 hosted agent 的復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**下一課:** [課程 2 — Agent 開發](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->