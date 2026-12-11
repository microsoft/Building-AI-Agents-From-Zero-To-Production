# 課程 1：AI 代理程式設計

在本課程中，您將為開發人員到職的第一週設計一個助理。您將選擇代理程式類型、決定由誰負責專家代理程式之間的路由，並為每項到職任務配對所需的工具與資料。

> **開始本課程之前.** 第一課著重概念，沒有程式碼需要執行。
> 從 [課程 2](../lesson-2-agent-development/README.md) 開始，您需要：一個 **Azure
> 訂用帳戶<strong> 且可存取 </strong>Microsoft Foundry**, 、已部署的 **`gpt-5.1` 模型**
> (`gpt-5-codex` 用於程式撰寫任務), **Python 3.12+**, 以及 **Azure CLI**
> (`az login`)。完整 [所需項目](../README.md#what-you-need) 清單與連結請參閱課程 README
> 中的說明。

## 什麼是 AI 代理程式？

![什麼是 AI 代理程式？](../../../translated_images/zh-TW/what-are-ai-agents.47a544a1d03481ab.webp)

代理程式使用模型和指示來決定如何執行任務。例如，當新進員工詢問「誰管理我的團隊？」時，員工代理程式應該查詢答案，而不是猜測。

- **模型與指示:** 模型負責解讀請求；指示則說明它的工作，以及何時應查詢目錄。
- **工具:** 工具讓代理程式能在模型之外執行動作，例如搜尋檔案或透過 API 查詢未解決的議題。
- **對話狀態:** 狀態會在對話回合之間保留脈絡。若要跨不同對話記住資訊，必須明確設計儲存與擷取機制；這不會自動發生。

## 選擇代理程式類型

在選擇工具之前，先決定您需要負責代理程式的哪些部分。Microsoft 會依各平台說明代理程式
類型，因此 Foundry 提示代理程式和 Microsoft 365 宣告式代理程式
並不是可以互換的名稱。先從這個正式環境問題開始： **由誰負責協調流程
和執行階段環境——Microsoft 還是您?** 協調流程是決定下一次模型呼叫、
工具、專家或核准步驟的邏輯。受控託管不一定代表 Microsoft 負責這些
邏輯：託管代理程式會在 Foundry 管理的基礎結構上執行您的程式碼。

### 從平台與責任分界開始

利用這份概覽，找出符合您到職情境所需的控制程度，
而不是預設選擇最有彈性的選項。

| 平台與選項 | 您提供的內容 | 由誰負責協調流程與執行？ | 適用時機 |
|---|---|---|---|
| **Foundry Agent Service：提示代理程式** | 模型、指示和支援的工具，儲存為具版本控管的設定 | Foundry 執行代理程式並協調其模型與工具；您透過 Responses API 呼叫它 | 指示和支援的工具足以完成任務，無須自訂執行階段程式碼 |
| **Foundry Agent Service：語音提示代理程式** | 語音代理程式的設定 | Foundry 管理協調流程；用戶端透過 Voice Live 連線 | 您需要即時語音互動，但不想自行託管語音協調流程 |
| **Foundry Agent Service：託管代理程式** | 您的程式碼與架構，封裝為容器 | 您負責應用程式邏輯；Foundry 提供端點、身分識別、擴展、工作階段及可觀測性 | 您需要自訂協調流程、中介軟體、狀態、分支、人工核准或多代理程式流程 |
| **Microsoft 365 Copilot：宣告式代理程式** | 指示、知識和動作 | Copilot 提供協調器與模型，無須額外託管引擎 | 您想在現有的協調流程和 Microsoft 365 控制機制內擴充 Copilot |
| **Microsoft 365 Copilot：自訂引擎代理程式** | 您的模型與協調流程 | 您負責引擎，並在 Microsoft 365 之外安排託管 | 您需要複雜或自主的工作流程，或代理程式之間的協作 |

本課程使用 **Microsoft Foundry**. 託管代理程式可以使用 Microsoft Agent Framework、
LangGraph、OpenAI Agents SDK 或其他架構；容器是部署邊界，
並不要求使用特定的協調流程程式庫。託管代理程式的長時間執行復原能力於
以下日期正式推出： **2026 年 10 月 28 日**. 這項功能正式推出並不表示每個
應用程式都會自動具備復原能力：設計時仍須考慮復原與重複動作的處理。

直接呼叫 **Responses API** 是另一種選擇，適用於由應用程式自行負責
定義且不需要儲存代理程式資源的情況。不要將這種模式與部署
具版本控管的提示代理程式或託管應用程式混淆。Foundry 宣告式工作流程 (預覽版) 已於
以下日期停止提供： **2026 年 12 月 1 日**; 新的自訂工作流程應在託管代理程式中使用 Microsoft
Agent Framework 進行以程式碼為基礎的協調。

### 將 Microsoft Copilot harness 視為執行階段選項

這個 **Microsoft Copilot harness** 提供由 Microsoft 管理的代理程式迴圈。它會隨著
工作進展選擇步驟、呼叫工具、套用可重複使用的技能、在沙箱中處理檔案，並
將範圍明確的工作委派給內建的子代理程式。它不是第四種 Foundry 代理程式類型。

在 Foundry 中，此 harness 已於 **2026 年 10 月 28 日進入公開預覽**. 如果
<strong>提示代理程式</strong> 需要多步驟的工具、技能、檔案或命令作業，且不想讓您的
團隊負責運作迴圈，就可以選擇它。資源仍是提示代理程式，透過其專屬的
Responses API 端點呼叫。其功能包括檔案系統、Shell、網頁擷取和子代理程式
工具、封裝於 `SKILL.md` 資料夾中的技能，以及相容的 MCP 工具。每段對話都有
各自獨立的沙箱工作區。

> **重點:** 在 Foundry 中，Microsoft Copilot harness **(預覽版)** 只能在
> 建立代理程式時選擇；不支援切換現有代理程式。此執行階段不支援
> 自備模型。Microsoft 不建議將預覽版用於正式環境工作負載。

在 [已儲存代理程式實驗](../lesson-2-agent-development/saved-agents/README.md):
中比較兩種執行階段：先請預設提示代理程式提供檢查清單，再請 harness 儲存一份並在下一回合讀取。

Copilot Studio 除了標準 harness，也提供 Microsoft Copilot harness。
自然語言製作功能 **(預覽版)** 取代明確的主題製作；技能取代
提示工具，而掛勾取代主題以處理生命週期行為。它包含原生 Code
Interpreter 和記憶功能 **(預覽版)**, ，並以用量計費，使用 **Copilot Credits**.
Studio 的升級功能 **(預覽版)** 可從標準代理程式建立新的 harness 代理程式；不要
假設 Foundry 的選擇限制在各平台上完全相同。

### 分別考量正式環境的決策

如果支援的行為已足夠，就選擇由 Microsoft 管理的迴圈。如果您需要自行負責
架構、協調流程、中介軟體、相依性或程序模型，就選擇託管代理程式。
無論選擇哪一種，都應在部署前檢視身分識別、工具權限、核准邊界、追蹤及
成本。受控執行階段並不會免除您對工具行為的責任。

對 Microsoft 365 使用者而言，宣告式代理程式會繼承 Microsoft 365 的安全性、合規性和
負責任 AI 控制機制。自訂引擎代理程式讓您擁有控制權，但引擎的安全性
和合規性責任仍由您承擔。Foundry 代理程式也可以發佈至 Microsoft
Teams 和 Microsoft 365 Copilot：使用者在哪裡使用代理程式，並不能決定由誰負責其引擎。

> **重點:** 希望由 Microsoft 執行決策迴圈？請選擇宣告式代理程式或 Foundry
> 提示代理程式；只有在接受預覽條款後，才考慮在 Foundry 中使用 Copilot harness **(預覽版)** 。
> 需要自行負責該迴圈？請選擇自訂引擎代理程式或 Foundry 託管代理程式。

### 本課程為何使用託管代理程式

您的開發人員到職代理程式涵蓋 <strong>員工搜尋</strong>, <strong>任務推薦</strong> 和
<strong>程式碼助理</strong> 等職責。Microsoft Agent Framework 讓您自行負責它們之間的路由、
交接和多代理程式協調，而不必依賴固定的受控迴圈。 **這就是
課程 4 部署託管代理程式的原因.** 該部署刻意從單一使用工具的
代理程式開始，涵蓋員工搜尋、學習和程式撰寫，而非完整的專家工作流程；課程 2–3
會教授交接，課程 7 則會加入網路連接的對等代理程式。託管代理程式保留了日後自訂
協調流程的可能性，同時不需要您自行管理託管基礎結構。

## 我們的 AI 代理程式使用案例

![我們要建置什麼？](../../../translated_images/zh-TW/what-are-we-building.1ff3b9a752eb8570.webp)

在本課程中，我們將建置一個 AI 代理程式應用程式，協助新進開發人員加入我們的 AI 代理程式開發團隊!

在開始任何開發工作之前，建立成功的 AI 代理程式應用程式的第一步，是明確定義我們預期使用者如何與 AI 代理程式互動的情境。

在此應用程式中，我們將使用以下情境：

**情境 1**:  新員工加入組織後，想進一步了解所加入的團隊，以及如何與團隊成員聯繫。

**情境 2:** 新員工想知道最適合自己著手的第一項任務是什麼。

**情境 3:** 新員工想收集學習資源和程式碼範例，協助自己開始完成這項任務。

## 找出工具與服務

既然已建立這些情境，下一步就是將它們對應到 AI 代理程式完成任務所需的工具和服務。

這個過程屬於脈絡工程，因為我們將著重於確保 AI 代理程式在適當的時間取得完成任務所需的正確脈絡。

讓我們逐一檢視各個情境，列出每個代理程式的任務、工具和預期成果，落實良好的代理式設計。

![代理程式設計](../../../translated_images/zh-TW/agent-design.07edb7ae37f47803.webp)

### 情境 1－員工搜尋代理程式

<strong>任務</strong> －回答組織員工相關問題，例如到職日期、目前團隊、所在地和上一個職位。

<strong>工具</strong> －目前員工名單與組織圖的資料存放區

<strong>成果</strong> －能從資料存放區擷取資訊，回答一般組織問題及特定員工相關問題。

### 情境 2－任務推薦代理程式

<strong>任務</strong> －根據新員工的開發經驗，提出 1 到 3 個適合其處理的議題。

<strong>工具</strong> －使用 GitHub MCP Server 取得未解決的議題並建立開發人員個人檔案

<strong>成果</strong> －將開發人員近期可見的提交記錄與其指定存放庫中未解決的議題配對。如果可用的歷史記錄太少，無法提出建議，則說明缺少哪些資訊。

### 情境 3－程式碼助理代理程式

<strong>任務</strong> －根據「任務推薦」代理程式推薦的未解決議題，研究並提供資源，產生程式碼片段來協助員工。

<strong>工具</strong> －使用 Microsoft Learn MCP 尋找資源；使用程式撰寫模型產生自訂程式碼片段。

<strong>成果</strong> －如果您要求更多程式撰寫協助，工作流程會使用 Microsoft Learn MCP
尋找資源，然後交接給程式撰寫代理程式，產生附有說明的程式碼片段。
隨附的程式撰寫範例會使用模型產生程式碼，但不會在 Code
Interpreter 中執行該程式碼。

## 設計代理程式應用程式架構

既然已定義每個代理程式，接下來建立架構圖，幫助我們了解各代理程式如何依任務共同或獨立運作：

![代理程式架構](../../../translated_images/zh-TW/agent-architecture.4fd5efa371e77a3c.webp)

在課程 2 中，GitHub 任務推薦程式會獨立執行。如果您需要研究或撰寫程式碼的協助，請將推薦的議題複製到到職工作流程中。工作流程本身會在員工、學習和程式撰寫專家之間進行路由。

## 後續步驟

既然已設計好各個代理程式與代理式系統，接下來讓我們進入下一課，開發這些代理程式!

## 資源

- [Foundry Agent Service 概觀](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理程式](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示代理程式中使用 Microsoft Copilot harness (預覽版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告與託管代理程式復原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 驅動的代理程式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比較 Microsoft 365 Copilot 的宣告式代理程式與自訂引擎代理程式](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 與 Foundry Agent Service 整合](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry 宣告式工作流程停用與移轉](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [長時間執行的託管代理程式復原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**下一步:** [課程 2——代理程式開發](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->