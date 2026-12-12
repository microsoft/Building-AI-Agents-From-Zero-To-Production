# 從零到正式環境打造 AI 代理程式

![從零到正式環境打造 AI 代理程式](../../translated_images/zh-TW/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 多語言支援

#### 翻譯由 [Co-op Translator 維護](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[阿拉伯文](../ar/README.md) | [孟加拉文](../bn/README.md) | [保加利亞文](../bg/README.md) | [緬甸文 (緬甸)](../my/README.md) | [中文 (簡體)](../zh-CN/README.md) | [中文 (繁體，香港)](../zh-HK/README.md) | [中文 (繁體，澳門)](../zh-MO/README.md) | [中文 (繁體，台灣)](./README.md) | [克羅埃西亞文](../hr/README.md) | [捷克文](../cs/README.md) | [丹麥文](../da/README.md) | [荷蘭文](../nl/README.md) | [愛沙尼亞文](../et/README.md) | [芬蘭文](../fi/README.md) | [法文](../fr/README.md) | [德文](../de/README.md) | [希臘文](../el/README.md) | [希伯來文](../he/README.md) | [印度文](../hi/README.md) | [匈牙利文](../hu/README.md) | [印尼文](../id/README.md) | [義大利文](../it/README.md) | [日文](../ja/README.md) | [卡納達文](../kn/README.md) | [高棉文](../km/README.md) | [韓文](../ko/README.md) | [立陶宛文](../lt/README.md) | [馬來文](../ms/README.md) | [馬拉雅拉姆文](../ml/README.md) | [馬拉地文](../mr/README.md) | [尼泊爾文](../ne/README.md) | [奈及利亞皮欽語](../pcm/README.md) | [挪威文](../no/README.md) | [波斯文 (波斯語)](../fa/README.md) | [波蘭文](../pl/README.md) | [葡萄牙文 (巴西)](../pt-BR/README.md) | [葡萄牙文 (葡萄牙)](../pt-PT/README.md) | [旁遮普文 (古木基文)](../pa/README.md) | [羅馬尼亞文](../ro/README.md) | [俄文](../ru/README.md) | [塞爾維亞文 (西里爾字母)](../sr/README.md) | [斯洛伐克文](../sk/README.md) | [斯洛維尼亞文](../sl/README.md) | [西班牙文](../es/README.md) | [史瓦希里文](../sw/README.md) | [瑞典文](../sv/README.md) | [他加祿文 (菲律賓文)](../tl/README.md) | [坦米爾文](../ta/README.md) | [泰盧固文](../te/README.md) | [泰文](../th/README.md) | [土耳其文](../tr/README.md) | [烏克蘭文](../uk/README.md) | [烏都文](../ur/README.md) | [越南文](../vi/README.md)

> **偏好在本機複製儲存庫?**
>
> 此儲存庫包含 50 多種語言的翻譯，會大幅增加下載大小。若要在不下載翻譯的情況下複製儲存庫，請使用 sparse checkout：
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
> 這樣就能取得完成課程所需的一切，而且下載速度快得多。
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## 教授 AI 代理程式開發生命週期基礎的課程

[![GitHub 授權](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub 貢獻者](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub 問題](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub 提取要求](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![歡迎提交 PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 開始使用

本課程包含多堂課程，涵蓋建置及部署 AI 代理程式的基礎知識。

每堂課都會以前一堂為基礎，因此建議從頭開始，依序學到最後。

若想進一步探索 AI 代理程式主題，可以參考 [AI Agents For Beginners 課程](https://aka.ms/ai-agents-beginners).

### 認識其他學員，獲得問題解答

如果您在建置 AI 代理程式時遇到困難或有任何疑問，請加入我們專屬的 Discord 頻道，位於 [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### 需求項目

第 1 和第 5 堂課著重於設計與正式環境決策。其他課程都包含可執行的範例。您可以 [複製此儲存庫](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) 以建立自己的副本。

本課程目前使用下列項目：

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) —一個已部署 **GPT-5 系列** 模型 (例如 `gpt-5.1`)。請 <strong>勿</strong> 使用已淘汰的 GPT-4o / GPT-4.1 模型。
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) —請使用 `az login` 登入後再執行任何範例
- **Python 3.12 或更新版本**

開始之前，請確認您可以存取這些服務。

**模型生命週期:** Foundry 模型會依照已公布的時程淘汰。截至 2026 年 12 月 10 日，Microsoft Learn 列出的 `gpt-5-codex` (程式碼代理程式所使用的模型) 將於 **2027 年 3 月 17 日** 以及 `gpt-5.1` 於 **2027 年 7 月 13 日**; 較新的 GPT-5 和 GPT-6 模型已普遍提供。大多數文字代理程式範例會從環境變數讀取部署名稱，例如 `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` 或 `MODEL_DEPLOYMENT`；有些範例需要設定此變數，其他範例則提供預設值。若要改用較新的模型，請部署該模型，並變更範例中的變數或已儲存的代理程式設定。少數資訊清單會直接指定模型，包括第 8 堂課的 `azure.yaml`。開始之前，請查看 [模型淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。每週 CI 檢查會在本課程列出的模型即將淘汰時發出警告。

### 在容器中開發

此 [devcontainer 設定](../../.devcontainer/devcontainer.json) 提供 Python 3.12、
Node.js 22、Azure CLI、Azure Developer CLI (`azd`)、Docker CLI，以及 Python 和 Bicep
的 VS Code 擴充功能。也可在 GitHub Codespaces 中使用。

1. 若要進行本機開發，請安裝 Docker Desktop (或其他相容於 Docker 的執行階段) 和 VS Code 的 **Dev Containers** 擴充功能，然後啟動 Docker。
2. 在 VS Code 中開啟此儲存庫，並執行 **Dev Containers: Reopen in Container** （從命令選擇區執行），或為此儲存庫建立 Codespace。
3. 等待設定程序將根目錄的 Python 需求套件安裝至 `/home/vscode/.venvs/course`；此路徑會自動用於 Python 和新的終端機。請勿啟用在主機作業系統上建立的虛擬環境。
4. 在根目錄建立 `.env` 並以 [`.env.example`](../../.env.example)為範本，保留任何現有值，並填入 Microsoft Foundry 專案及模型設定。
5. 在容器終端機中使用 `az login --use-device-code`登入。部署課程也請執行 `azd auth login --use-device-code`.

依照課程指示執行範例。DevUI 連接埠 **8090-8096**, A2A
伺服器連接埠 **9000**, 以及 ChatKit 連接埠 **3000** 和 **8001** 都會自動轉送。
容器設定期間不會啟動任何代理程式，也不會佈建任何 Azure 資源。

第 4 堂課還需要其他後端、託管代理程式及前端相依項目。請依照該課的
[設定指示](./lesson-4-agentdeployment/README.md)，並為其 Python 元件分別使用
虛擬環境，讓每個元件使用自己的需求套件。
請在前端目錄中使用 `npm ci`
安裝前端套件。

開發容器中的 Python 3.12 可執行課程範例及 ChatKit。至於
託管執行階段本身，請使用其 Python 3.13 Dockerfile，或使用該課程的 `azd` 原始程式碼
部署；兩者都會獨立於開發容器選擇執行階段。

使用以瀏覽器為基礎的 GitHub Codespaces 時，請從該目錄啟動前端
並明確允許轉送的主機名稱，方法是執行
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

容器可以存取主機 Docker daemon，以建置第 4 堂課的映像。請只在其中開啟
受信任的儲存庫，因為 Docker 存取權可控制主機上的 daemon。
主機上的 Azure 認證不會掛載至容器；重新建置後，請在容器內再次登入。現有的
檔案 `.env` 絕不會在容器設定期間遭到覆寫。

> **💰 費用與清除.** 實作課程會建立實際的 Azure 資源——Microsoft Foundry
> 專案、模型部署、向量儲存區，以及 (第 4 至第 6 堂課中的) 託管代理程式和工具箱。
> 這些資源在存在期間可能會產生費用。完成一堂課或整個課程後，請刪除
> 不再需要的資源。最簡單的做法是將所有資源放在專用資源
> 群組中，完成後刪除整個群組：
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> 您也可以在 Foundry 入口網站中刪除個別代理程式、向量儲存區和工具箱。

> **模型說明.** 本課程透過 **Microsoft Foundry**. 提供所有模型。它 <strong>不會</strong>
> 使用 *GitHub Models；該服務已於*, 淘汰 **2026 年 7 月 30 日** ——Microsoft Foundry 是
> 官方的遷移途徑。如果您有呼叫 GitHub Models 的舊程式碼，請改用 Foundry
> 模型部署。

請從 [選擇代理程式類型](./lesson-1-agent-design/README.md#choosing-an-agent-type)
開始，比較 Foundry 提示詞代理程式與託管代理程式、Microsoft Copilot harness **(預覽版)** （位於 Foundry）、以及 Microsoft 365 Copilot 代理程式。本課程將 Developer Onboarding Agent 的
邏輯保留在您的程式碼中，同時由 Foundry 管理其正式環境託管。
若要透過程式碼了解差異，請執行

範例。 [已儲存的提示詞代理程式與受管理的 harness 實驗室](./lesson-2-agent-development/saved-agents/README.md)。預設的提示詞代理程式會傳回入職檢查清單。harness 範例會將清單儲存至對話工作區，並在下一輪讀取。若要讓 Foundry 執行您自己的 Python 程序，請改用 [第 4 堂課](./lesson-4-agentdeployment/README.md) 。選擇模型、工具或預覽版執行階段之前，請查看 [Foundry 可用性表](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 。

## 🗃️ 課程

| <strong>課程</strong>         | <strong>說明</strong>                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [代理程式設計](./lesson-1-agent-design/README.md)       | 介紹「Developer Onboarding」代理程式使用案例，以及如何設計有效的代理程式  |
| [代理程式開發](./lesson-2-agent-development/README.md)  | 使用 Microsoft Agent Framework (MAF)建置一組專門代理程式，協助新進開發人員完成入職流程。       |
| [代理程式評估](./lesson-3-agent-evals/README.md)  | 使用 Microsoft Foundry，了解 AI 代理程式的執行成效，以及如何改善。 |
| [代理程式部署](./lesson-4-agentdeployment/README.md)   | 使用 Microsoft Foundry 託管代理程式和 OpenAI ChatKit，了解如何將 AI 代理程式部署至正式環境。       |
| [正式環境託管代理程式](./lesson-5-hosted-agents-production/README.md)   | 將託管代理程式推進至企業級正式環境：比較託管代理程式與 Capability Hosts、自備儲存體、記憶體及治理。       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | 只需定義一次工具，並集中管理：建置工具箱，透過單一 MCP 端點讓代理程式使用，並安全地為工具設定版本。       |
| [多代理與 A2A](./lesson-7-multi-agent-a2a/README.md)   | 將代理組合為網路服務：透過開放的 Agent-to-Agent (A2A) 協定公開代理，並將遠端代理作為同儕使用。       |
| [在自己的 AKS 上託管代理 (預覽)](./lesson-8-hosted-agents-on-aks/README.md)   | 在您管理的 Kubernetes 叢集上執行託管代理：自備 AKS、共用作業模式、叢集部署前檢查，以及部署逐步說明。       |
| [代理最佳化工具 (預覽)](./lesson-9-agent-optimizer/README.md)   | 透過以評估為導向的循環改進代理：評分基準版本、讓 Agent Optimizer 提出候選方案，然後檢閱並套用最佳方案。       |
| [例行工作 (預覽)](./lesson-10-routines/README.md)   | 依排程或事件執行代理、查看執行記錄，並刪除例行工作以停止耗用 token。       |
| [語音代理](./lesson-11-voice-agents/README.md)   | 讓代理開口說話：建立受管理的語音代理、不使用麥克風便可透過 Python 與其交談，並涵蓋事件流程、延遲和安全性。       |
| [正式環境監控](./lesson-12-production-monitoring/README.md)   | 代理上線後的作業：將追蹤資料傳送至 Application Insights、使用 KQL 查詢，並透過持續評估為即時流量評分 (預覽).       |
| [CI/代理的 CD](./lesson-13-agent-cicd/README.md)   | 避免代理退步：在 GitHub Actions 中執行評估和冒煙測試，並將經過測試的版本升級至正式環境。       |
| [記憶與技能 (預覽)](./lesson-14-memory-and-skills/README.md)   | 讓代理在不同對話間保有長期記憶，並封裝可重複使用、有版本控管的技能以附加至代理。       |


## 驗證範例

此 [課程驗證工作流程](../../.github/workflows/smoke-test-hosted-agent.yml) 會在提取要求、推送至 `main`以及每週執行。每週執行會偵測此存放庫以外的變更，包括相依性、新版 azd 或 Foundry 擴充功能，以及文件移動。這些工作需要網路存取權才能安裝套件，但 **不需要 Azure 帳戶、模型部署、PAT 或真實憑證 `.env`**.

| 檢查項目 | 在本機重現 |
| --- | --- |
| Python 範例行為與 SDK 相容性 | 請使用 <strong>獨立的虛擬環境</strong> 在存放庫根目錄中 (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13，符合其執行階段)和 `lesson-4-agentdeployment/chatkit-server` (3.12)。在每個環境中執行 `python -m pip install -r requirements.txt`, `python -m pip check`，然後執行 `python -m unittest discover -v -s tests`. |
| 存放庫契約 | 根目錄測試套件的一部分 (`tests/test_repository_contracts.py`)。若 azd 定義指向不存在的進入點、Dockerfile 或專案資料夾、讀取未記錄的變數，或包含 CI 未執行的測試套件，就會失敗。它也會掃描原始碼，找出已淘汰的模型、舊版用戶端，以及即時識別碼或密碼。 |
| ChatKit 前端 | 從 `lesson-4-agentdeployment/chatkit-server/frontend`執行 `npm ci` 以及 `npm run build` 並使用 Node.js 22。 |
| 部署封裝 | CI 會編譯選用的登錄檔 Bicep，使用固定版本的需求套件建置第 4 課託管代理和第 8 課 AKS 代理的 Docker 映像，並對 `/readiness` 進行探測。每個 `azd ai agent doctor --local-only` 都會使用不可路由的測試端點執行 `azure.yaml` 課程中的 (託管、受管理的測試平台和 [由 AKS 託管的](./lesson-8-hosted-agents-on-aks/README.md) 目前)。提取要求會使用固定版本的 azd 和擴充功能 (`.github/azd-extensions.txt`)；每週執行也會安裝最新版本，並使用 `azd ext install microsoft.foundry`。它不會部署代理。 |
| 工作流程語法 | CI 會對課程工作流程以及第 13 課的部署和評估範本執行 actionlint。在本機執行 `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| 文件中記載的 azd 命令 | `python .github/scripts/check_azd_docs.py` 會檢查 Markdown 範例和 GitHub Actions `run:` 區塊；若 `azd` 命令、子命令或旗標不存在於已安裝的 CLI 中，就會失敗。安裝 `.github/azd-extensions.txt`中列出的擴充功能後執行；不需要登入。 |
| 模型生命週期 | 在每週執行時， `python .github/scripts/check_model_lifecycle.py` 會將原始碼中提及的每個模型與 [Learn 的淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)進行比較。淘汰前 180 天會發出警告，前 60 天則會失敗。 |
| 文件與語法 | CI 會編譯追蹤中的 Python 檔案，並檢查來源 Markdown 中的本機路徑、錨點和公開連結。不會編輯產生的翻譯。 |

**哪些項目需要 Azure:** 本機檢查無法確認模型在您所在的區域是否可用、身分識別是否能讀取您的資料，或代理是否能提供實用的回答。若要對一個 <strong>現有的</strong> 部署進行冒煙測試，請執行 **Foundry 課程驗證 → 執行工作流程** 於 `main`。選擇 `hosted`, `prompt`或 `harness` ，並提供相應的代理名稱。提示/測試平台檢查會驗證已儲存的執行階段，透過代理範圍的 Responses 端點傳送提示，要求取得已完成且非空的文字，並清除其對話。託管檢查會使用 [第 4 課的冒煙測試案例](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)。這兩個工作都不會部署代理。

設定存放庫變數 `FOUNDRY_PROJECT_ENDPOINT`，以及密碼 `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` 和 `AZURE_SUBSCRIPTION_ID` ，以供 [使用 OIDC 同盟的 GitHub 身分識別](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ，並具備 **Foundry 使用者** 對測試專案的存取權。模型和工具呼叫可能會產生費用。請使用 [第 3 課](./lesson-3-agent-evals/README.md) 進行品質評估；冒煙測試成功不代表品質分數良好。

## 🎒 其他課程

我們團隊也推出其他課程! 歡迎參閱：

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
[![機器學習初學者課程](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![資料科學初學者課程](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI 初學者課程](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![網路安全初學者課程](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![網頁開發初學者課程](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT 初學者課程](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR 開發初學者課程](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot 系列
[![AI 協作程式設計 Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C# Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot 冒險](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## 參與貢獻

本專案歡迎各界貢獻和建議。大多數貢獻都需要您同意
貢獻者授權合約 (CLA) ，聲明您有權利，且確實願意授予我們
使用您貢獻內容的權利。詳情請參閱 <https://cla.opensource.microsoft.com>.

提交提取要求時，CLA 機器人會自動判斷您是否需要提供
CLA，並為提取要求加上適當標記 (（例如，狀態檢查、留言）)。只要依照
機器人提供的指示操作即可。凡是使用我們 CLA 的存放庫，您只需完成一次此程序。

本專案採用 [Microsoft 開放原始碼行為準則](https://opensource.microsoft.com/codeofconduct/).
如需詳細資訊，請參閱 [行為準則常見問題](https://opensource.microsoft.com/codeofconduct/faq/) ，或
聯絡 [opencode@microsoft.com](mailto:opencode@microsoft.com) 提出其他問題或意見。

## 商標

本專案可能包含專案、產品或服務的商標或標誌。經授權使用 Microsoft
商標或標誌時，須遵守並依循
[Microsoft 商標與品牌指引](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
在本專案的修改版本中使用 Microsoft 商標或標誌，不得造成混淆或暗示 Microsoft 贊助。
任何第三方商標或標誌的使用，均須遵守該第三方的政策。

## 取得協助

如果您遇到困難，或對建置 AI 應用程式有任何疑問，歡迎加入：

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

如果您在建置過程中有產品意見或遇到錯誤，請前往：

[![Microsoft Foundry 開發人員論壇](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->