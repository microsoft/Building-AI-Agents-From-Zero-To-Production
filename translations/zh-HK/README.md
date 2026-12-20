# 由零開始打造投入生產環境的 AI 代理

![由零開始打造投入生產環境的 AI 代理](../../translated_images/zh-HK/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 多語言支援

#### 翻譯由以下團隊維護： [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[阿拉伯文](../ar/README.md) | [孟加拉文](../bn/README.md) | [保加利亞文](../bg/README.md) | [緬甸文 (緬甸)](../my/README.md) | [中文 (簡體)](../zh-CN/README.md) | [中文 (繁體（香港）)](./README.md) | [中文 (繁體（澳門）)](../zh-MO/README.md) | [中文 (繁體（台灣）)](../zh-TW/README.md) | [克羅地亞文](../hr/README.md) | [捷克文](../cs/README.md) | [丹麥文](../da/README.md) | [荷蘭文](../nl/README.md) | [愛沙尼亞文](../et/README.md) | [芬蘭文](../fi/README.md) | [法文](../fr/README.md) | [德文](../de/README.md) | [希臘文](../el/README.md) | [希伯來文](../he/README.md) | [印地文](../hi/README.md) | [匈牙利文](../hu/README.md) | [印尼文](../id/README.md) | [意大利文](../it/README.md) | [日文](../ja/README.md) | [卡納達文](../kn/README.md) | [高棉文](../km/README.md) | [韓文](../ko/README.md) | [立陶宛文](../lt/README.md) | [馬來文](../ms/README.md) | [馬拉雅拉姆文](../ml/README.md) | [馬拉地文](../mr/README.md) | [尼泊爾文](../ne/README.md) | [尼日利亞皮欽語](../pcm/README.md) | [挪威文](../no/README.md) | [波斯文 (法爾西文)](../fa/README.md) | [波蘭文](../pl/README.md) | [葡萄牙文 (巴西)](../pt-BR/README.md) | [葡萄牙文 (葡萄牙)](../pt-PT/README.md) | [旁遮普文 (古木基文)](../pa/README.md) | [羅馬尼亞文](../ro/README.md) | [俄文](../ru/README.md) | [塞爾維亞文 (西里爾字母)](../sr/README.md) | [斯洛伐克文](../sk/README.md) | [斯洛文尼亞文](../sl/README.md) | [西班牙文](../es/README.md) | [斯瓦希里文](../sw/README.md) | [瑞典文](../sv/README.md) | [他加祿文 (菲律賓文)](../tl/README.md) | [泰米爾文](../ta/README.md) | [泰盧固文](../te/README.md) | [泰文](../th/README.md) | [土耳其文](../tr/README.md) | [烏克蘭文](../uk/README.md) | [烏爾都文](../ur/README.md) | [越南文](../vi/README.md)

> **偏好在本機複製存放庫?**
>
> 此存放庫包含 50 多種語言的翻譯，大幅增加了下載大小。如要在複製時略過翻譯，請使用稀疏檢出：
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> 這樣你便可用快得多的下載速度，取得完成課程所需的一切。
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## 教授 AI 代理開發生命週期基礎知識的課程

[![GitHub 授權條款](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub 貢獻者](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub 問題](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub 提取要求](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![歡迎提交 PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 開始使用

本課程包含多節課堂，涵蓋建立及部署 AI 代理的基礎知識。

每節課堂都會建基於上一節的內容，因此建議你從頭開始，逐步完成整個課程。

如果你想進一步了解 AI 代理相關主題，可以參閱 [AI 代理入門課程](https://aka.ms/ai-agents-beginners).

### 認識其他學習者，並解答你的疑問

如果你遇到困難，或對建立 AI 代理有任何疑問，請加入我們專設的 Discord 頻道，位置在 [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 所需項目

第 1 和第 5 課著重設計和生產環境決策。其他課堂則包含可執行的範例。你可以 [複製此存放庫](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 以建立自己的副本。

本課程目前使用以下項目：

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — 一個已部署 **GPT-5 系列** 模型 (例如 `gpt-5.1`)。請 <strong>不要</strong> 使用已淘汰的 GPT-4o / 及 GPT-4.1 模型。
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — 執行任何範例前，請先使用 `az login` 登入
- **Python 3.12 或更新版本**

開始前，請確保你可以使用這些服務。

**模型生命週期:** Foundry 模型會按已公布的時間表淘汰。截至 2026 年 12 月 10 日，Microsoft Learn 列出的 `gpt-5-codex` (編碼代理所用模型) 將於 **2027 年 3 月 17 日** 及 `gpt-5.1` 於 **2027 年 7 月 13 日**; 淘汰；較新的 GPT-5 和 GPT-6 模型則已普遍推出。大部分文字代理範例會從環境變數讀取部署名稱，例如 `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` 或 `MODEL_DEPLOYMENT`；部分範例要求設定此變數，其他則提供預設值。如要改用較新的模型，請先部署模型，再更改範例中的變數或已儲存的代理設定。部分資訊清單會直接指定模型，包括第 8 課的 `azure.yaml`。開始前請查看 [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。每週 CI 檢查會在本課程指定的模型即將淘汰時發出警告。

### 在容器中開發

此 [devcontainer 設定](../../.devcontainer/devcontainer.json) 使用公開的
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` 映像，並提供 Python 3.12、
Node.js 22、Azure CLI、Azure Developer CLI (`azd`)、Docker CLI，以及適用於 VS Code 的 Python 和 Bicep
擴充功能。此設定亦適用於 GitHub Codespaces。 `3-` 前綴會固定
映像的主版本； `3.12` 則會將 Python 固定至課程 CI 使用的版本。
設定容器不需要私人登錄或登入 Azure。

1. 如要在本機開發，請安裝 Docker Desktop (或其他兼容 Docker 的執行環境) 以及 VS Code **Dev Containers** 擴充功能，然後啟動 Docker。
2. 在 VS Code 中開啟此存放庫，並執行 **Dev Containers: Reopen in Container** （從命令選擇區選取），或為此存放庫建立 Codespace。
3. 等待設定程序在根目錄安裝 Python 需求套件，位置為 `/home/vscode/.venvs/course`，此項目會自動為 Python 和新終端機選取。請勿啟用在主機作業系統上建立的虛擬環境。
4. 在根目錄建立 `.env` 檔案，從 [`.env.example`](../../.env.example)複製內容並保留任何現有值，然後填入 Microsoft Foundry 專案和模型設定。
5. 在容器終端機中，使用 `az login --use-device-code`登入。部署課堂亦請執行 `azd auth login --use-device-code`.

按照課堂指示執行範例。DevUI 連接埠 **8090-8096**, A2A
伺服器連接埠 **9000**, 和 ChatKit 連接埠 **3000** 及 **8001** 會自動轉送。
設定容器時不會啟動任何代理，也不會佈建 Azure 資源。

第 4 課需要額外的後端、代管代理及前端相依項目。請按照其
[設定指示](./lesson-4-agentdeployment/README.md)操作，並為其 Python 元件使用獨立的
虛擬環境，確保各自使用自己的需求套件。
使用以下指令安裝前端套件： `npm ci`
請在前端目錄中執行。

開發容器中的 Python 3.12 可執行課程範例及 ChatKit。如要執行
代管執行環境本身，請使用其 Python 3.13 Dockerfile，或課堂的 `azd` 來源
部署；兩者都會獨立於開發容器選取執行環境。

使用以瀏覽器為基礎的 GitHub Codespaces 時，請在該目錄中啟動前端，
並透過明確允許其轉送主機名稱來執行
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

容器可以存取主機 Docker daemon，以建置第 4 課的映像。只開啟
可信任的存放庫，因為 Docker 存取權可讓容器控制主機上的 daemon。
主機上的 Azure 認證不會掛載至容器；重新建置容器
後，請再次登入。現有的 `.env` 檔案絕不會被容器設定程序覆寫。

> **💰 費用及清理.** 實作課堂會建立實際的 Azure 資源——Microsoft Foundry
> 專案、模型部署、向量儲存區，以及 (第 4 至第 6 課中的) 代管代理和工具箱。
> 這些資源在存續期間可能會產生費用。完成一節課堂或整個課程後，請刪除
> 不再需要的資源。最簡單的方法是將所有項目放在專用資源
> 群組中，完成後刪除整個群組：
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> 你亦可以在 Foundry 入口網站中，刪除個別代理、向量儲存區和工具箱。

> **模型備註.** 本課程透過 **Microsoft Foundry**. 提供所有模型。它 <strong>並</strong>
> 不會使用 *GitHub Models*, （該服務已於 **2026 年 7 月 30 日** 淘汰）——Microsoft Foundry 是
> 官方遷移途徑。如果你有使用 GitHub Models 的舊程式碼，請改為指向 Foundry
> 模型部署。

從 [選擇代理類型](./lesson-1-agent-design/README.md#choosing-an-agent-type)
開始，比較 Foundry 提示代理和代管代理、Microsoft Copilot harness **(預覽版)** （位於
Foundry）以及 Microsoft 365 Copilot 代理。課程會將 Developer Onboarding Agent 的
邏輯保留在你的程式碼中，同時由 Foundry 管理其生產環境代管。

如要查看程式碼中的差異，請執行 [已儲存提示代理與受管理 harness 實驗室](./lesson-2-agent-development/saved-agents/README.md)。預設提示代理會傳回入職清單。harness 範例會將清單儲存至對話工作區，並在下一輪讀取。若要讓 Foundry 執行你自己的 Python 程序，請改用 [第 4 課](./lesson-4-agentdeployment/README.md) 。選擇模型、工具或預覽版執行環境前，請查看 [Foundry 可用性表](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 。

## 🗃️ 課堂

| <strong>課堂</strong>         | <strong>說明</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [代理設計](./lesson-1-agent-design/README.md)       | 介紹「Developer Onboarding」代理使用案例，以及如何設計有效的代理  |
| [代理開發](./lesson-2-agent-development/README.md)  | 使用 Microsoft Agent Framework (MAF)建立一組專門代理，協助新開發人員熟悉工作環境。       |
| [代理評估](./lesson-3-agent-evals/README.md)  | 使用 Microsoft Foundry，了解 AI 代理的表現，以及如何改善其效能。 |
| [代理部署](./lesson-4-agentdeployment/README.md)   | 使用 Microsoft Foundry 代管代理和 OpenAI ChatKit，了解如何將 AI 代理部署至生產環境。       |
| [生產環境代管代理](./lesson-5-hosted-agents-production/README.md)   | 將代管代理投入企業級生產環境：比較代管代理與 Capability Hosts、自備儲存空間、記憶功能及治理。       |
| [Microsoft 工具箱](./lesson-6-toolbox/README.md)   | 只需定義一次工具，並由中央統一管理：建立工具箱，透過單一 MCP 端點供代理程式使用，並安全地為工具設定版本。       |
| [多代理程式與 A2A](./lesson-7-multi-agent-a2a/README.md)   | 將代理程式組合成網絡服務：透過開放的 Agent-to-Agent (A2A) 通訊協定公開代理程式，並以對等方式使用遠端代理程式。       |
| [在自己的 AKS 上託管代理程式 (預覽)](./lesson-8-hosted-agents-on-aks/README.md)   | 在由你管理的 Kubernetes 叢集上執行託管代理程式：自備 AKS、共用操作模式、叢集部署前檢查，以及部署操作指南。       |
| [代理程式最佳化工具 (預覽)](./lesson-9-agent-optimizer/README.md)   | 透過以評估為依據的循環改進代理程式：為基準評分，讓代理程式最佳化工具提出候選方案，再檢視並套用最佳方案。       |
| [例行作業 (預覽)](./lesson-10-routines/README.md)   | 按排程或回應事件執行代理程式、查看執行記錄，並刪除例行作業以停止消耗 Token。       |
| [語音代理程式](./lesson-11-voice-agents/README.md)   | 讓代理程式開口說話：建立受管理的語音代理程式，無需咪高峰即可透過 Python 與它交談，並了解事件流程、延遲和安全性。       |
| [正式環境監控](./lesson-12-production-monitoring/README.md)   | 在代理程式推出後持續管理：將追蹤資料傳送至 Application Insights，使用 KQL 查詢，並透過持續評估為即時流量評分 (預覽).       |
| [代理程式 CI/CD/避免代理程式退步：在 GitHub Actions 中執行評估和冒煙測試，並將經測試的版本推廣至正式環境。](./lesson-13-agent-cicd/README.md)   | 記憶與技能       |
| [預覽 (讓代理程式在不同對話間保留長期記憶，並封裝可重複使用、已設定版本的技能，以便附加至代理程式。)](./lesson-14-memory-and-skills/README.md)   | 驗證範例       |


## 驗證範例

課程驗證工作流程 [課程驗證工作流程](../../.github/workflows/smoke-test-hosted-agent.yml) 會在提取要求、推送至 `main`，以及每週執行。每週執行會捕捉此存放庫以外的變更，包括相依項目、新版 azd 或 Foundry 擴充功能，以及文件位置變更。這些工作需要網絡存取權以安裝套件，但 **不需要 Azure 帳戶、模型部署、PAT 或真實的 `.env`**.

| 檢查 | 在本機重現 |
| --- | --- |
| Python 範例的行為和 SDK 相容性 | 在存放庫根目錄中使用 <strong>獨立的虛擬環境</strong> 於存放庫根目錄 (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13，與其執行階段相符)，並 `lesson-4-agentdeployment/chatkit-server` (3.12)。在每個環境中執行 `python -m pip install -r requirements.txt`, `python -m pip check`，然後執行 `python -m unittest discover -v -s tests`. |
| 開發容器 | CI 會建置完整的 `.devcontainer` 設定，包括其功能和 `postCreateCommand`，然後執行 `python -m pip check` 以及根目錄測試套件，作為 `vscode` 課程虛擬環境中的一部分。若要重現，請在 VS Code 或 Codespaces 中重建開發容器，並在其終端機中執行這些檢查。存放庫合約測試亦要求其 Python 版本符合課程 CI 矩陣。 |
| 存放庫合約 | 根目錄測試套件的一部分 (`tests/test_repository_contracts.py`)。如果 azd 定義指向不存在的進入點、Dockerfile 或專案資料夾、讀取未記錄的變數，或包含 CI 不會執行的測試套件，此測試便會失敗。它亦會掃描原始碼，檢查是否使用已停用的模型、舊版用戶端，以及實際識別碼或密碼。 |
| ChatKit 前端 | 從 `lesson-4-agentdeployment/chatkit-server/frontend`執行 `npm ci` 和 `npm run build` ，並使用 Node.js 22。 |
| 部署封裝 | CI 會編譯可選的登錄檔 Bicep，根據固定版本的需求建置第 4 課託管代理程式和第 8 課 AKS 代理程式的 Docker 映像，並在每個映像上探測 `/readiness` 。它會使用 `azd ai agent doctor --local-only` 在每個 `azure.yaml` 課程的 (託管、受管理的測試框架，以及 [由 AKS 託管的](./lesson-8-hosted-agents-on-aks/README.md) 目前)。提取要求會使用固定版本的 azd 和擴充功能 (`.github/azd-extensions.txt`)；每週執行亦會使用 `azd ext install microsoft.foundry`安裝最新版本。它不會部署代理程式。 |
| 工作流程語法 | CI 會對課程工作流程，以及第 13 課的部署和評估範本執行 actionlint。在本機執行 `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| 已記錄的 azd 指令 | `python .github/scripts/check_azd_docs.py` 會檢查 Markdown 範例和 GitHub Actions `run:` 區塊；如果已安裝的 CLI 中沒有某個 `azd` 指令、子命令或旗標，就會失敗。安裝 `.github/azd-extensions.txt`中列出的擴充功能後執行；無需登入。 |
| 模型生命週期 | 在每週執行時， `python .github/scripts/check_model_lifecycle.py` 會將來源中提及的每個模型與 [Learn 的停用時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)進行比較。它會在停用前 180 日發出警告，並在停用前 60 日失敗。 |
| 文件和語法 | CI 會編譯已追蹤的 Python 檔案，並檢查來源 Markdown 中的本機路徑、錨點和公開連結。產生的翻譯不會編輯。 |

**哪些項目需要 Azure:** 本機檢查無法確認模型是否在你的區域提供、身分是否可以讀取你的資料，或代理程式是否能提供實用答案。若要對 <strong>現有的</strong> 部署進行冒煙測試，請執行 **Foundry 課程驗證 → 執行工作流程** 於 `main`。選擇 `hosted`, `prompt`，或 `harness` 並提供相應的代理程式名稱。提示/測試框架檢查會驗證已儲存的執行階段，透過代理程式範圍的 Responses 端點傳送提示，要求取得已完成且非空白的文字，並清理其對話。託管檢查會使用 [第 4 課的冒煙測試案例](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)。這兩項工作都不會部署代理程式。

設定存放庫變數 `FOUNDRY_PROJECT_ENDPOINT`，以及密碼 `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` 和 `AZURE_SUBSCRIPTION_ID` ，用於 [採用 OIDC 同盟的 GitHub 身分](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) 並具備 **Foundry 使用者** 對測試專案的存取權。模型和工具呼叫可能會產生費用。使用 [第 3 課](./lesson-3-agent-evals/README.md) 進行品質評估；冒煙測試成功並不代表品質評分。

## 🎒 其他課程

我們的團隊製作了其他課程! 歡迎參閱：

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![初學者適用的 LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![初學者適用的 LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![初學者適用的 LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / 代理程式
[![初學者適用的 AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的 Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的 MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的 AI 代理程式](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### 生成式 AI 系列
[![初學者適用的生成式 AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### 核心學習
[![初學者適用的機器學習](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的數據科學](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的 AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的網絡安全](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![初學者適用的網頁開發](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的物聯網](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者適用的 XR 開發](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot 系列
[![使用 Copilot 進行 AI 配對編程](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![適用於 C 的 Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot 冒險之旅](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 貢獻

本專案歡迎提交貢獻和建議。大部分貢獻都要求你同意
貢獻者授權協議 (CLA) ，聲明你有權利並確實授予我們
使用你的貢獻的權利。詳情請瀏覽 <https://cla.opensource.microsoft.com>.

提交提取要求時，CLA 機械人會自動判斷你是否需要提供
CLA，並為提取要求加上相應標示 (例如狀態檢查、留言)。只需按照機械人提供的指示
操作即可。對於所有使用我們 CLA 的存放庫，你只需完成一次此程序。

本專案已採納 [Microsoft 開放原始碼行為守則](https://opensource.microsoft.com/codeofconduct/).
如需更多資訊，請參閱 [行為守則常見問題](https://opensource.microsoft.com/codeofconduct/faq/) 或
聯絡 [opencode@microsoft.com](mailto:opencode@microsoft.com) 提出其他問題或意見。

## 商標

本專案可能包含專案、產品或服務的商標或標誌。獲授權使用 Microsoft
商標或標誌時，須遵守並依循
[Microsoft 商標與品牌指南](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
修改本專案版本時使用 Microsoft 商標或標誌，不得造成混淆，亦不得暗示 Microsoft 對該版本提供贊助。
任何第三方商標或標誌的使用，均須遵守相關第三方的政策。

## 取得協助

如果你遇到困難，或對建立 AI 應用程式有任何疑問，歡迎加入：

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

如要提供產品意見，或在建立過程中遇到錯誤，請瀏覽：

[![Microsoft Foundry 開發人員論壇](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->