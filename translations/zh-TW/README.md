# 從零到正式環境：打造 AI 代理

![從零到正式環境：打造 AI 代理](../../translated_images/zh-TW/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 多語言支援

#### 翻譯由 [Co-op Translator 維護](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[阿拉伯文](../ar/README.md) | [孟加拉文](../bn/README.md) | [保加利亞文](../bg/README.md) | [緬甸文 (緬甸)](../my/README.md) | [中文 (簡體)](../zh-CN/README.md) | [中文 (繁體，香港)](../zh-HK/README.md) | [中文 (繁體，澳門)](../zh-MO/README.md) | [中文 (繁體，台灣)](./README.md) | [克羅埃西亞文](../hr/README.md) | [捷克文](../cs/README.md) | [丹麥文](../da/README.md) | [荷蘭文](../nl/README.md) | [愛沙尼亞文](../et/README.md) | [芬蘭文](../fi/README.md) | [法文](../fr/README.md) | [德文](../de/README.md) | [希臘文](../el/README.md) | [希伯來文](../he/README.md) | [印地文](../hi/README.md) | [匈牙利文](../hu/README.md) | [印尼文](../id/README.md) | [義大利文](../it/README.md) | [日文](../ja/README.md) | [卡納達文](../kn/README.md) | [高棉文](../km/README.md) | [韓文](../ko/README.md) | [立陶宛文](../lt/README.md) | [馬來文](../ms/README.md) | [馬拉雅拉姆文](../ml/README.md) | [馬拉地文](../mr/README.md) | [尼泊爾文](../ne/README.md) | [奈及利亞皮欽語](../pcm/README.md) | [挪威文](../no/README.md) | [波斯文 (法爾西文)](../fa/README.md) | [波蘭文](../pl/README.md) | [葡萄牙文 (巴西)](../pt-BR/README.md) | [葡萄牙文 (葡萄牙)](../pt-PT/README.md) | [旁遮普文 (古木基文)](../pa/README.md) | [羅馬尼亞文](../ro/README.md) | [俄文](../ru/README.md) | [塞爾維亞文 (西里爾字母)](../sr/README.md) | [斯洛伐克文](../sk/README.md) | [斯洛維尼亞文](../sl/README.md) | [西班牙文](../es/README.md) | [斯瓦希里文](../sw/README.md) | [瑞典文](../sv/README.md) | [塔加洛文 (菲律賓文)](../tl/README.md) | [坦米爾文](../ta/README.md) | [泰盧固文](../te/README.md) | [泰文](../th/README.md) | [土耳其文](../tr/README.md) | [烏克蘭文](../uk/README.md) | [烏爾都文](../ur/README.md) | [越南文](../vi/README.md)

> **偏好在本機複製儲存庫?**
>
> 此儲存庫包含 50 多種語言的翻譯，大幅增加了下載大小。若要在不下載翻譯的情況下複製儲存庫，請使用 sparse checkout：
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
> 這樣就能以快得多的速度下載完成課程所需的一切。
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## 教授 AI 代理開發生命週期基礎的課程

[![GitHub 授權條款](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub 貢獻者](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub 問題](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub 提取要求](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![歡迎提交 PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 開始使用

本課程包含一系列課程，涵蓋建置及部署 AI 代理的基礎知識。

每堂課都會以前一堂課為基礎，因此建議從頭開始，依序完成所有課程。

如果想進一步探索 AI 代理相關主題，可以參考 [AI 代理入門課程](https://aka.ms/ai-agents-beginners).

### 認識其他學習者並獲得問題解答

如果遇到困難，或對建置 AI 代理有任何疑問，請加入專屬的 Discord 頻道，網址位於 [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 需求項目

第 1 和第 5 課著重於設計與正式環境的決策。其他課程則包含可執行的範例。你可以 [複製此儲存庫](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 來建立自己的副本。

本課程目前使用以下項目：

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ——一個已部署 **GPT-5 系列** 模型 (例如 `gpt-5.1`)。請 <strong>勿</strong> 使用已退役的 GPT-4o / GPT-4.1 模型。
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) ——請先使用 `az login` 登入，再執行任何範例
- **Python 3.12 或更新版本**

開始之前，請確認你可以使用這些服務。

**模型生命週期:** Foundry 模型會依照已公布的時程退役。截至 2026 年 12 月 10 日，Microsoft Learn 列出的 `gpt-5-codex` (程式碼代理模型) 退役日期為 **2027 年 3 月 17 日** ，而 `gpt-5.1` 則是 **2027 年 7 月 13 日**; 較新的 GPT-5 和 GPT-6 模型已普遍推出。大多數文字代理範例會從環境變數讀取部署名稱，例如 `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` 或 `MODEL_DEPLOYMENT`；部分範例需要設定此變數，其他範例則提供預設值。若要改用較新的模型，請部署該模型，並變更範例中的變數或已儲存的代理設定。有些資訊清單會直接指定模型，包括第 8 課的 `azure.yaml`。開始之前，請先查看 [模型退役時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。每週執行的 CI 檢查會在本課程提及的模型即將退役時發出警告。

### 在容器中開發

此 [devcontainer 設定](../../.devcontainer/devcontainer.json) 使用公開的
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` 映像，並提供 Python 3.12、
Node.js 22、Azure CLI、Azure Developer CLI (`azd`)、Docker CLI，以及適用於 VS Code 的 Python 和 Bicep
擴充功能。此設定也適用於 GitHub Codespaces。 `3-` 前綴會固定
映像的主要版本； `3.12` 則會將 Python 固定為本課程 CI 使用的版本。
設定容器不需要私人登錄檔或登入 Azure。

1. 若要在本機開發，請安裝 Docker Desktop (或其他與 Docker 相容的執行環境) 以及 VS Code 的 **Dev Containers** 擴充功能，然後啟動 Docker。
2. 在 VS Code 中開啟此儲存庫，並執行 **Dev Containers: Reopen in Container** （從命令選擇區執行），或為此儲存庫建立 Codespace。
3. 等待設定程序在根目錄安裝 Python 需求套件，這些套件會自動套用於 Python 和新的終端機 `/home/vscode/.venvs/course`。請勿啟用在主機作業系統上建立的虛擬環境。
4. 在根目錄建立 `.env` ，並保留任何現有值，然後填入 Microsoft Foundry 專案和模型設定。 [`.env.example`](../../.env.example)from
5. 在容器終端機中使用 `az login --use-device-code`登入。若要進行部署課程，也請執行 `azd auth login --use-device-code`.

依照課程指示執行範例。DevUI 連接埠 **8090-8096**, 、A2A
伺服器連接埠 **9000**, 和 ChatKit 連接埠 **3000** 、以及 **8001** 會自動轉送。
設定容器時不會啟動代理，也不會佈建 Azure 資源。

第 4 課需要額外的後端、託管代理和前端相依項目。請依照該課的
[設定指示](./lesson-4-agentdeployment/README.md)操作，並為其 Python 元件使用不同的
虛擬環境，確保各元件使用自己的需求套件。
在前端目錄中使用 `npm ci`
安裝前端套件。

開發容器中的 Python 3.12 可執行本課程範例和 ChatKit。至於
託管執行階段本身，請使用其 Python 3.13 Dockerfile 或該課的 `azd` 原始碼
部署；兩者都會獨立於開發容器選取執行階段。

使用瀏覽器版 GitHub Codespaces 時，請在該目錄中啟動前端
並透過明確允許轉送的主機名稱來執行
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

此容器可以存取主機的 Docker daemon，以建置第 4 課的映像。請只在其中開啟
可信任的儲存庫，因為 Docker 存取權可讓你控制主機上的 daemon。
主機上的 Azure 認證不會掛載到容器中；請在容器內重新登入
並於重建容器後再次登入。現有的 `.env` 檔案絕不會被容器設定程序覆寫。

> **💰 費用與清除.** 實作課程會建立實際的 Azure 資源——Microsoft Foundry
> 專案、模型部署、向量存放區，以及 (第 4 至第 6 課中的) 託管代理和工具箱。
> 這些資源在存續期間可能產生費用。完成一堂課或整個課程後，請刪除
> 不再需要的資源。最簡單的做法是將所有資源放在專用資源
> 群組中，並在完成後刪除整個群組：
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> 你也可以透過 Foundry 入口網站，個別刪除代理、向量存放區和工具箱。

> **模型注意事項.** 本課程透過 **Microsoft Foundry**. 提供所有模型。課程 <strong>不</strong>
> 使用 *GitHub Models*, ，該服務已於 **2026 年 7 月 30 日** 退役；Microsoft Foundry 是
> 官方遷移途徑。如果你有呼叫 GitHub Models 的舊程式碼，請改為指向 Foundry
> 模型部署。

請從 [選擇代理類型](./lesson-1-agent-design/README.md#choosing-an-agent-type)
開始，比較 Foundry 提示詞代理和託管代理、Microsoft Copilot harness **(預覽版)** （位於
Foundry），以及 Microsoft 365 Copilot 代理。課程將 Developer Onboarding Agent 的
邏輯保留在你的程式碼中，同時由 Foundry 管理其正式環境代管。

若要查看程式碼中的差異，請執行 [已儲存的提示詞代理和受管理的 harness 實驗室](./lesson-2-agent-development/saved-agents/README.md)。預設提示詞代理會傳回入職檢查清單。harness 範例會將清單儲存至對話工作區，並在下一輪讀取。若需要 Foundry 執行你自己的 Python 程序，請改用 [第 4 課](./lesson-4-agentdeployment/README.md) 。選擇模型、工具或預覽版執行階段之前，請先查看 [Foundry 可用性表](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 。

## 🗃️ 課程

| <strong>課程</strong>         | <strong>說明</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [代理設計](./lesson-1-agent-design/README.md)       | 介紹「Developer Onboarding」代理的使用案例，以及如何設計有效的代理  |
| [代理開發](./lesson-2-agent-development/README.md)  | 使用 Microsoft Agent Framework (MAF)，建置一組專用代理，協助新進開發人員完成入職流程。       |
| [代理評估](./lesson-3-agent-evals/README.md)  | 使用 Microsoft Foundry，了解 AI 代理的執行成效，以及如何改善代理。 |
| [代理部署](./lesson-4-agentdeployment/README.md)   | 使用 Microsoft Foundry 託管代理和 OpenAI ChatKit，了解如何將 AI 代理部署至正式環境。       |
| [正式環境託管代理](./lesson-5-hosted-agents-production/README.md)   | 讓託管代理投入企業級正式環境：託管代理與功能主機、自帶儲存空間、記憶體和治理。       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | 只需定義一次工具並集中管理：建立工具箱，透過單一 MCP 端點供代理程式使用，並安全地為工具進行版本控管。       |
| [多代理程式與 A2A](./lesson-7-multi-agent-a2a/README.md)   | 將代理程式組合成網路服務：透過開放的代理程式對代理程式 (A2A) 通訊協定公開代理程式，並將遠端代理程式作為對等節點使用。       |
| [在您自己的 AKS 上託管代理程式 (預覽版)](./lesson-8-hosted-agents-on-aks/README.md)   | 在您管理的 Kubernetes 叢集上執行託管代理程式：自備 AKS、共用作業模式、叢集部署前檢查，以及部署逐步指南。       |
| [代理程式最佳化工具 (預覽版)](./lesson-9-agent-optimizer/README.md)   | 透過評估驅動的循環改善代理程式：為基準評分、讓代理程式最佳化工具提出候選方案，然後檢閱並套用最佳方案。       |
| [例行工作 (預覽版)](./lesson-10-routines/README.md)   | 依排程或事件觸發執行代理程式、查看執行記錄，並刪除例行工作以停止消耗權杖。       |
| [語音代理程式](./lesson-11-voice-agents/README.md)   | 讓代理程式開口說話：建立受管理的語音代理程式，從 Python 在沒有麥克風的情況下與它對話，並了解事件流程、延遲和安全性。       |
| [正式環境監控](./lesson-12-production-monitoring/README.md)   | 在代理程式推出後進行操作：將追蹤資料傳送至 Application Insights、使用 KQL 查詢，並透過持續評估為即時流量評分 (預覽版).       |
| [CI//CD for Agents](./lesson-13-agent-cicd/README.md)   | 避免代理程式退步：在 GitHub Actions 中執行評估和冒煙測試，並將經測試的版本推進至正式環境。       |
| [記憶與技能 (預覽版)](./lesson-14-memory-and-skills/README.md)   | 讓代理程式在不同對話間保有長期記憶，並封裝可重複使用、具版本控管的技能，以附加至代理程式。       |


## 驗證範例

此 [課程驗證工作流程](../../.github/workflows/smoke-test-hosted-agent.yml) 會在提取要求、推送至 `main`以及每週執行。每週執行可偵測此存放庫之外的變更，包括相依性、新版 azd 或 Foundry 擴充功能的發行，以及文件的移動。這些工作需要網路存取才能安裝套件，但 **不需要 Azure 帳戶、模型部署、PAT 或實際的 `.env`**.

| 檢查項目 | 在本機重現 |
| --- | --- |
| Python 範例行為與 SDK 相容性 | 使用 <strong>獨立的虛擬環境</strong> 於存放庫根目錄中 (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13，與其執行階段相符)，並 `lesson-4-agentdeployment/chatkit-server` (3.12)。在每個環境中執行 `python -m pip install -r requirements.txt`, `python -m pip check`，接著執行 `python -m unittest discover -v -s tests`. |
| 開發容器 | CI 會建置完整的 `.devcontainer` 組態，包括其功能與 `postCreateCommand`，然後執行 `python -m pip check` 以及根目錄測試套件，作為 `vscode` 課程虛擬環境中的檢查。若要重現，請在 VS Code 或 Codespaces 中重建開發容器，並在其終端機中執行這些檢查。存放庫契約測試也要求其 Python 版本符合課程 CI 矩陣。 |
| 存放庫契約 | 根目錄測試套件的一部分 (`tests/test_repository_contracts.py`)。若 azd 定義指向不存在的進入點、Dockerfile 或專案資料夾，讀取未記錄的變數，或有 CI 未執行的測試套件，此測試就會失敗。它也會掃描原始碼，找出已淘汰的模型、舊版用戶端，以及即時識別碼或機密。 |
| ChatKit 前端 | 從 `lesson-4-agentdeployment/chatkit-server/frontend`執行 `npm ci` 以及 `npm run build` 並使用 Node.js 22。 |
| 部署封裝 | CI 會編譯選用的登錄檔 Bicep，使用固定版本的需求套件建置第 4 課託管代理程式與第 8 課 AKS 代理程式的 Docker 映像，並對 `/readiness` 進行探測。它會以 `azd ai agent doctor --local-only` 上不可路由的測試端點執行 `azure.yaml` 課程中的每個 (託管、受管理的測試框架，以及 [由 AKS 託管的](./lesson-8-hosted-agents-on-aks/README.md) 目前)。提取要求會使用固定版本的 azd 和擴充功能 (`.github/azd-extensions.txt`)；每週執行也會安裝最新版本，並使用 `azd ext install microsoft.foundry`。它不會部署代理程式。 |
| 工作流程語法 | CI 會對課程工作流程及第 13 課的部署和評估範本執行 actionlint。在本機執行 `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| 已記錄的 azd 命令 | `python .github/scripts/check_azd_docs.py` 會檢查 Markdown 範例和 GitHub Actions `run:` 區塊；如果已安裝的 CLI 中缺少某個 `azd` 命令、子命令或旗標，就會失敗。請在安裝 `.github/azd-extensions.txt`中列出的擴充功能後執行；不需要登入。 |
| 模型生命週期 | 在每週執行時， `python .github/scripts/check_model_lifecycle.py` 會將原始碼中提及的所有模型與 [Learn 的淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)進行比較。模型淘汰前 180 天會發出警告，前 60 天則會失敗。 |
| 文件與語法 | CI 會編譯受追蹤的 Python 檔案，並檢查來源 Markdown 中的本機路徑、錨點和公開連結。產生的翻譯不會編輯。 |

**需要 Azure 的項目:** 本機檢查無法確認模型在您的區域是否可用、身分識別是否能讀取您的資料，或代理程式是否能提供有用的回答。若要對 <strong>現有的</strong> 部署進行冒煙測試，請執行 **Foundry 課程驗證 → 執行工作流程** 位於 `main`。選擇 `hosted`, `prompt`，或 `harness` 並提供相應的代理程式名稱。提示/測試框架檢查會驗證已儲存的執行階段，透過代理程式範圍的 Responses 端點傳送提示，要求取得已完成且非空白的文字，並清除其對話。託管檢查會使用 [第 4 課冒煙測試案例](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)。這兩項工作都不會部署代理程式。

設定存放庫變數 `FOUNDRY_PROJECT_ENDPOINT`以及密碼 `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` 和 `AZURE_SUBSCRIPTION_ID` 以取得 [透過 OIDC 同盟的 GitHub 身分識別](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) 並具備 **Foundry 使用者** 對測試專案的存取權。模型和工具呼叫可能會產生費用。請使用 [第 3 課](./lesson-3-agent-evals/README.md) 進行品質評估；冒煙測試成功不代表取得品質分數。

## 🎒 其他課程

我們的團隊製作了其他課程! 歡迎參考：

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j 初學者課程](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js 初學者課程](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain 初學者課程](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / 代理程式
[![AZD 初學者課程](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI 初學者課程](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP 初學者課程](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI 代理程式初學者課程](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### 生成式 AI 系列
[![生成式 AI 初學者課程](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![生成式 AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### 核心學習
[![機器學習初學者課程](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![資料科學初學者課程](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI 初學者課程](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![網路安全初學者課程](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![網頁開發初學者課程](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![物聯網初學者課程](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR 開發初學者課程](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot 系列
[![AI 結對程式設計的 Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C# 的 Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot 冒險之旅](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 參與貢獻

本專案歡迎各界參與貢獻並提出建議。大多數貢獻都需要您同意一份
貢獻者授權協議 (（CLA）) ，聲明您有權利且確實授予我們
使用您貢獻內容的權利。詳情請參閱 <https://cla.opensource.microsoft.com>.

提交提取要求時，CLA 機器人會自動判斷您是否需要提供
CLA，並在提取要求中加上適當標記 (（例如狀態檢查、留言）)。只要依照
機器人提供的指示操作即可。對於所有採用我們 CLA 的存放庫，您只需要完成一次。

本專案已採用 [Microsoft 開放原始碼行為準則](https://opensource.microsoft.com/codeofconduct/).
如需詳細資訊，請參閱 [行為準則常見問題](https://opensource.microsoft.com/codeofconduct/faq/) 或
聯絡 [opencode@microsoft.com](mailto:opencode@microsoft.com) ，提出其他問題或意見。

## 商標

本專案可能包含專案、產品或服務的商標或標誌。Microsoft 商標
或標誌的授權使用須遵循
[Microsoft 商標與品牌指南](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
在本專案的修改版本中使用 Microsoft 商標或標誌時，不得造成混淆，也不得暗示 Microsoft 為該專案背書。
任何第三方商標或標誌的使用，均須遵循該第三方的政策。

## 取得協助

如果您遇到困難，或對建置 AI 應用程式有任何疑問，請加入：

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

如果您在建置時有產品意見回饋或發現錯誤，請前往：

[![Microsoft Foundry 開發人員論壇](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->