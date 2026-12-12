# 建構 AI 代理：從零到投入生產

![建構 AI 代理：從零到投入生產](../../translated_images/zh-HK/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 多語言支援

#### 翻譯由以下團隊維護 [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[阿拉伯文](../ar/README.md) | [孟加拉文](../bn/README.md) | [保加利亞文](../bg/README.md) | [緬甸文 (緬甸)](../my/README.md) | [中文 (簡體)](../zh-CN/README.md) | [中文 (繁體（香港）)](./README.md) | [中文 (繁體（澳門）)](../zh-MO/README.md) | [中文 (繁體（台灣）)](../zh-TW/README.md) | [克羅地亞文](../hr/README.md) | [捷克文](../cs/README.md) | [丹麥文](../da/README.md) | [荷蘭文](../nl/README.md) | [愛沙尼亞文](../et/README.md) | [芬蘭文](../fi/README.md) | [法文](../fr/README.md) | [德文](../de/README.md) | [希臘文](../el/README.md) | [希伯來文](../he/README.md) | [印地文](../hi/README.md) | [匈牙利文](../hu/README.md) | [印尼文](../id/README.md) | [意大利文](../it/README.md) | [日文](../ja/README.md) | [卡納達文](../kn/README.md) | [高棉文](../km/README.md) | [韓文](../ko/README.md) | [立陶宛文](../lt/README.md) | [馬來文](../ms/README.md) | [馬拉雅拉姆文](../ml/README.md) | [馬拉地文](../mr/README.md) | [尼泊爾文](../ne/README.md) | [尼日利亞皮欽語](../pcm/README.md) | [挪威文](../no/README.md) | [波斯文 (波斯語)](../fa/README.md) | [波蘭文](../pl/README.md) | [葡萄牙文 (巴西)](../pt-BR/README.md) | [葡萄牙文 (葡萄牙)](../pt-PT/README.md) | [旁遮普文 (古木基文)](../pa/README.md) | [羅馬尼亞文](../ro/README.md) | [俄文](../ru/README.md) | [塞爾維亞文 (西里爾字母)](../sr/README.md) | [斯洛伐克文](../sk/README.md) | [斯洛文尼亞文](../sl/README.md) | [西班牙文](../es/README.md) | [斯瓦希里文](../sw/README.md) | [瑞典文](../sv/README.md) | [他加祿文 (菲律賓文)](../tl/README.md) | [泰米爾文](../ta/README.md) | [泰盧固文](../te/README.md) | [泰文](../th/README.md) | [土耳其文](../tr/README.md) | [烏克蘭文](../uk/README.md) | [烏爾都文](../ur/README.md) | [越南文](../vi/README.md)

> **偏好在本機複製儲存庫?**
>
> 此儲存庫包含 50 多種語言的翻譯，會大幅增加下載大小。如要在複製時排除翻譯，請使用 sparse checkout：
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
> 這樣便能以快得多的速度下載完成課程所需的一切內容。
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## 教授 AI 代理開發生命週期基礎知識的課程

[![GitHub 授權條款](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub 貢獻者](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub 問題](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub 提取要求](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![歡迎提交 PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 開始使用

本課程包含多節課，涵蓋建構及部署 AI 代理的基礎知識。

每節課都建基於上一節課的內容，因此建議從頭開始，按順序學到最後。

如想進一步了解 AI 代理相關主題，可以參閱 [AI 代理入門課程](https://aka.ms/ai-agents-beginners).

### 認識其他學員，解答疑問

如果你在建構 AI 代理時遇到困難或有任何疑問，歡迎加入我們專設的 Discord 頻道： [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 所需項目

第 1 和第 5 課著重於設計和投入生產時的決策。其他課程則包含可執行的範例。你可以 [fork 此儲存庫](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 以建立自己的副本。

本課程目前使用以下項目：

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — 一個已部署 **GPT-5 系列** 模型 (例如 `gpt-5.1`)。請 <strong>不要</strong> 使用已停用的 GPT-4o / GPT-4.1 模型。
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — 使用以下項目登入 `az login` 然後再執行任何範例
- **Python 3.12 或更新版本**

開始之前，請確保你可以存取這些服務。

**模型生命週期:** Foundry 模型會按已公布的時間表退役。截至 2026 年 12 月 10 日，Microsoft Learn 列出 `gpt-5-codex` (程式碼代理所用的模型) 將於 **2027 年 3 月 17 日** 以及 `gpt-5.1` 於 **2027 年 7 月 13 日**; 較新的 GPT-5 和 GPT-6 模型已普遍提供。大部分文字代理範例會從環境變數讀取部署名稱，例如 `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` 或 `MODEL_DEPLOYMENT`；部分範例要求設定該變數，其他範例則提供預設值。如要改用較新的模型，請部署該模型，並更改範例中的變數或已儲存的代理設定。少數資訊清單會直接指定模型，包括第 8 課的 `azure.yaml`。開始之前，請查看 [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。每週執行的 CI 檢查會在本課程提及的模型即將退役時發出警告。

### 在容器中開發

此 [devcontainer 設定](../../.devcontainer/devcontainer.json) 提供 Python 3.12、
Node.js 22、Azure CLI、Azure Developer CLI (`azd`)、Docker CLI，以及適用於 VS Code 的 Python 和 Bicep
擴充功能。亦支援 GitHub Codespaces。

1. 如要在本機開發，請安裝 Docker Desktop (或其他相容 Docker 的執行環境) 以及 VS Code **Dev Containers** 擴充功能，然後啟動 Docker。
2. 在 VS Code 中開啟此儲存庫，然後執行 **Dev Containers: Reopen in Container** （從命令選擇區執行），或為此儲存庫建立 Codespace。
3. 等候設定程序在根目錄安裝 Python 需求套件 `/home/vscode/.venvs/course`；該環境會自動用於 Python 和新終端機。請勿啟用在主機作業系統上建立的虛擬環境。
4. 在根目錄建立 `.env` ，參考 [`.env.example`](../../.env.example)並保留現有值，然後填入你的 Microsoft Foundry 專案和模型設定。
5. 在容器終端機中使用以下項目登入 `az login --use-device-code`。如要進行部署課程，亦請執行 `azd auth login --use-device-code`.

按照課程指示執行範例。DevUI 連接埠 **8090-8096**, 、A2A
伺服器連接埠 **9000**, 和 ChatKit 連接埠 **3000** 及 **8001** 會自動轉送。
容器設定期間不會啟動任何代理，也不會佈建任何 Azure 資源。

第 4 課需要額外的後端、託管代理及前端相依項目。請按照其
[設定指示](./lesson-4-agentdeployment/README.md)，並為其 Python 元件分別使用
虛擬環境，讓每個元件使用各自的需求套件。
在其前端目錄中使用以下指令安裝前端套件 `npm ci`
。

開發容器中的 Python 3.12 可執行本課程範例及 ChatKit。如要執行
託管執行環境本身，請使用其 Python 3.13 Dockerfile，或課程的 `azd` 原始碼
部署；兩者都會獨立於開發容器選用執行環境。

使用以瀏覽器為基礎的 GitHub Codespaces 時，請從該目錄啟動前端，
並在執行以下指令時明確允許轉送的主機名稱
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

容器可以存取主機的 Docker daemon，以建置第 4 課的映像檔。請只在其中開啟
可信任的儲存庫，因為 Docker 存取權可讓你控制主機上的 daemon。
主機上的 Azure 認證不會掛載至容器；請在容器內重新登入。
重建容器後，現有的 `.env` 檔案在容器設定期間絕不會被覆寫。

> **💰 費用及清理.** 實作課程會建立實際的 Azure 資源 — Microsoft Foundry
> 專案、模型部署、向量儲存區，以及 (第 4 至第 6 課中的) 託管代理和工具箱。
> 這些資源在存在期間可能會產生費用。完成某一課或整個課程後，請刪除
> 不再需要的資源。最簡單的做法是把所有資源放在專用資源
> 群組中，完成後刪除整個群組：
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> 你亦可在 Foundry 入口網站中個別刪除代理、向量儲存區和工具箱。

> **模型備註.** 本課程透過 **Microsoft Foundry**. 提供所有模型。它 <strong>不會</strong>
> 使用 *GitHub Models；該服務已於*, 退役 **2026 年 7 月 30 日** — Microsoft Foundry 是
> 官方遷移途徑。如果你有較舊的程式碼會呼叫 GitHub Models，請改為連接至 Foundry
> 模型部署。

從 [選擇代理類型](./lesson-1-agent-design/README.md#choosing-an-agent-type)
開始，比較 Foundry 提示詞代理和託管代理、Microsoft Copilot harness **(預覽版)** （位於
Foundry），以及 Microsoft 365 Copilot 代理。課程會將 Developer Onboarding Agent 的
邏輯保留在你的程式碼中，同時由 Foundry 管理其正式環境託管。

如要透過程式碼了解兩者的分別，請執行 [已儲存提示詞代理及受管理 harness 實驗室](./lesson-2-agent-development/saved-agents/README.md)。預設提示詞代理會傳回新員工入職清單。harness 範例會將清單儲存至對話工作區，並在下一輪讀取。需要 Foundry 執行你自己的 Python 程序時，請改用 [第 4 課](./lesson-4-agentdeployment/README.md) 。選擇模型、工具或預覽版執行環境之前，請查看 [Foundry 可用性表](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 。

## 🗃️ 課程

| <strong>課程</strong>         | <strong>說明</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [代理設計](./lesson-1-agent-design/README.md)       | 介紹「Developer Onboarding」代理的應用情境，以及如何設計有效的代理  |
| [代理開發](./lesson-2-agent-development/README.md)  | 使用 Microsoft Agent Framework (MAF)建構一組專門代理，協助新開發人員完成入職流程。       |
| [代理評估](./lesson-3-agent-evals/README.md)  | 使用 Microsoft Foundry 了解 AI 代理的表現，以及如何改善它們。 |
| [代理部署](./lesson-4-agentdeployment/README.md)   | 使用 Microsoft Foundry 託管代理和 OpenAI ChatKit，了解如何將 AI 代理部署至正式環境。       |
| [正式環境託管代理](./lesson-5-hosted-agents-production/README.md)   | 將託管代理部署至企業正式環境：比較託管代理與 Capability Hosts、使用自備儲存空間、記憶體及治理。       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | 只需定義一次工具，並在中央位置管理：建構工具箱，透過單一 MCP 端點讓代理使用，並安全地為工具進行版本管理。       |
| [多代理與 A2A](./lesson-7-multi-agent-a2a/README.md)   | 將代理組合成網絡服務：透過開放的 Agent-to-Agent (A2A) 通訊協定公開代理，並以對等方式使用遠端代理。       |
| [在自己的 AKS 上託管代理 (預覽)](./lesson-8-hosted-agents-on-aks/README.md)   | 在你管理的 Kubernetes 叢集上執行託管代理：使用自己的 AKS、共用作業模式、叢集預檢，以及部署操作指南。       |
| [Agent Optimizer (預覽)](./lesson-9-agent-optimizer/README.md)   | 透過由評估驅動的循環改善代理：為基準評分、讓 Agent Optimizer 提出候選方案，然後檢視並套用最佳方案。       |
| [例行程序 (預覽)](./lesson-10-routines/README.md)   | 按排程或回應事件執行代理、查看執行記錄，並刪除例行程序以停止消耗 token。       |
| [語音代理](./lesson-11-voice-agents/README.md)   | 讓代理能夠說話：建立受管理的語音代理，不使用咪高峰也能透過 Python 與它交談，並了解事件流程、延遲和安全性。       |
| [正式環境監控](./lesson-12-production-monitoring/README.md)   | 代理上線後的營運：將追蹤資料傳送至 Application Insights、使用 KQL 查詢，並透過持續評估為實時流量評分 (預覽).       |
| [CI/代理的 CD](./lesson-13-agent-cicd/README.md)   | 避免代理出現退步：在 GitHub Actions 中執行評估和冒煙測試，並將經測試的版本推廣至正式環境。       |
| [記憶與技能 (預覽)](./lesson-14-memory-and-skills/README.md)   | 讓代理在不同對話之間保留長期記憶，並封裝可重用、可版本控制的技能，以便附加至代理。       |


## 驗證範例

這個 [課程驗證工作流程](../../.github/workflows/smoke-test-hosted-agent.yml) 會在提取要求、推送至 `main`，以及每週執行。每週執行可捕捉此儲存庫以外的變更，包括相依項目、azd 或 Foundry 擴充功能的新版本，以及文件位置變更。這些工作需要網絡存取權才能安裝套件，但 **不需要 Azure 帳戶、模型部署、PAT 或實際 `.env`**.

| 檢查項目 | 本機重現 |
| --- | --- |
| Python 範例行為及 SDK 相容性 | 使用 <strong>獨立的虛擬環境</strong> 位於儲存庫根目錄 (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13，與其執行階段相符)，以及 `lesson-4-agentdeployment/chatkit-server` (3.12)。在每個環境中執行 `python -m pip install -r requirements.txt`, `python -m pip check`，然後執行 `python -m unittest discover -v -s tests`. |
| 儲存庫合約 | 屬於根目錄測試套件的一部分 (`tests/test_repository_contracts.py`)。如果 azd 定義指向不存在的進入點、Dockerfile 或專案資料夾、讀取未記錄的變數，或包含 CI 不會執行的測試套件，就會失敗。它亦會掃描原始碼，找出已停用的模型、舊版用戶端，以及實際識別碼或密碼。 |
| ChatKit 前端 | 從 `lesson-4-agentdeployment/chatkit-server/frontend`執行 `npm ci` 及 `npm run build` ，並使用 Node.js 22。 |
| 部署封裝 | CI 會編譯可選的 registry Bicep，使用已固定版本的需求檔建置第 4 課託管代理和第 8 課 AKS 代理的 Docker 映像，並探測 `/readiness` ，每個項目都會執行 `azd ai agent doctor --local-only` ，並在每個 `azure.yaml` （課程中的） (託管、受管理的測試工具和 [由 AKS 託管的](./lesson-8-hosted-agents-on-aks/README.md) 目前)。提取要求會使用已固定版本的 azd 和擴充功能 (`.github/azd-extensions.txt`)；每週執行亦會使用 `azd ext install microsoft.foundry`安裝最新版本。它不會部署代理。 |
| 工作流程語法 | CI 會對課程工作流程及第 13 課的部署和評估範本執行 actionlint。在本機執行 `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| 已記錄的 azd 命令 | `python .github/scripts/check_azd_docs.py` 會檢查 Markdown 範例和 GitHub Actions `run:` 區塊；若已安裝的 CLI 中找不到某個 `azd` 命令、子命令或旗標，就會失敗。請在安裝 `.github/azd-extensions.txt`列出的擴充功能後執行；無需登入。 |
| 模型生命週期 | 在每週執行時， `python .github/scripts/check_model_lifecycle.py` 會將原始碼提及的所有模型與 [Learn 的淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)進行比較。它會在淘汰前 180 日發出警告，並在淘汰前 60 日失敗。 |
| 文件和語法 | CI 會編譯受追蹤的 Python 檔案，並檢查來源 Markdown 中的本機路徑、錨點和公開連結。產生的翻譯不會編輯。 |

**哪些項目需要 Azure:** 本機檢查無法確認模型是否在你所在的區域提供、身分是否能讀取你的資料，或代理能否提供有用的答案。若要對 <strong>現有的</strong> 部署進行冒煙測試，請執行 **Foundry 課程驗證 → 執行工作流程** 於 `main`。選擇 `hosted`, `prompt`，或 `harness` 並提供相應的代理名稱。提示/測試工具檢查已儲存的執行階段，透過代理專屬的 Responses 端點傳送提示，要求取得已完成且非空的文字，並清理其對話。託管檢查會使用 [第 4 課的冒煙測試案例](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)。兩項工作都不會部署代理。

設定儲存庫變數 `FOUNDRY_PROJECT_ENDPOINT`，以及密碼 `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` 和 `AZURE_SUBSCRIPTION_ID` ，以供 [使用 OIDC 聯合驗證的 GitHub 身分](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ，並具備測試專案的 **Foundry User** 存取權。模型和工具呼叫可能會產生費用。質素評估請使用 [第 3 課](./lesson-3-agent-evals/README.md) ；冒煙測試成功並不代表質素評分。

## 🎒 其他課程

我們的團隊製作其他課程! 歡迎參閱：

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j 初學者課程](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js 初學者課程](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain 初學者課程](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / 代理
[![AZD 初學者課程](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI 初學者課程](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP 初學者課程](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI 代理初學者課程](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### 生成式 AI 系列
[![生成式 AI 初學者課程](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### 核心學習
[![初學者機器學習](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者數據科學](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者 AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者網絡安全](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![初學者網頁開發](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者物聯網](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![初學者 XR 開發](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot 系列
[![AI 配對程式設計 Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C# Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot 冒險之旅](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 貢獻

本專案歡迎各位作出貢獻和提出建議。大部分貢獻均須同意
貢獻者授權協議 (（CLA）) ，聲明你有權且確實授予我們
使用你所提交貢獻的權利。詳情請瀏覽 <https://cla.opensource.microsoft.com>.

提交提取要求時，CLA 機械人會自動判斷你是否需要提供
CLA，並為 PR 加上相應標示 (（例如狀態檢查、留言）)。只需按照
機械人提供的指示操作即可。使用我們 CLA 的所有儲存庫只需完成此程序一次。

本專案已採納 [Microsoft 開放原始碼行為守則](https://opensource.microsoft.com/codeofconduct/).
如需更多資訊，請參閱 [行為守則常見問題](https://opensource.microsoft.com/codeofconduct/faq/) 或
聯絡 [opencode@microsoft.com](mailto:opencode@microsoft.com) 提出其他問題或意見。

## 商標

本專案可能包含專案、產品或服務的商標或標誌。Microsoft
商標或標誌的授權使用須遵守並符合
[Microsoft 商標及品牌指引](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
在本專案的修改版本中使用 Microsoft 商標或標誌，不得造成混淆，亦不得暗示 Microsoft 提供贊助。
任何第三方商標或標誌的使用，均須遵守相關第三方的政策。

## 取得協助

如果你遇到困難，或對建立 AI 應用程式有任何疑問，歡迎加入：

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

如要提供產品意見，或回報建立應用程式時遇到的錯誤，請前往：

[![Microsoft Foundry 開發人員論壇](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->