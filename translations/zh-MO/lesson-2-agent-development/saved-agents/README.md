# 使用兩種 Foundry 提示執行環境執行相同的入門任務

一個 [已儲存的提示代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) 在你的 Foundry 專案中有名稱和版本。Foundry 會執行其指示。這與 Lesson 2 的 DevUI 範例不同，該範例由 Python 編排模型呼叫；也與 [Lesson 4 的託管代理程式](../../lesson-4-agentdeployment/README.md)不同，在該情況下，Foundry 會執行 <strong>你的程式碼</strong>.

| 試用項目 | 觀察重點 |
| --- | --- |
| [預設提示執行環境](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | 有版本的代理程式會回答清單問題。無需容器、自訂編排或 harness 工具。 |
| [Microsoft Copilot harness (公開預覽)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 仍然是提示代理程式。它可以將清單寫入其受管理的工作區，並在下一輪讀取。無需執行 Docker 映像或本機 harness。 |

## 1. 建立預設提示代理程式

安裝 [根目錄的必要套件](../../../../requirements.txt)，登入 `az login`，並複製 [`.env.example`](../../../../.env.example) 至 `.env` 在儲存庫根目錄設定 `FOUNDRY_PROJECT_ENDPOINT` 和 `FOUNDRY_MODEL` 為你的 <strong>專案</strong> 端點及 <strong>部署名稱</strong>. 你的身分需要具備該專案的 **Foundry User** 存取權。

在儲存庫根目錄執行：

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

尋找 `Created onboarding-…, version …` 之後應出現非空的清單。指令碼會建立名稱唯一的代理程式、開始對話、呼叫代理程式的 Responses 端點，並在結束時刪除對話及範例代理程式。SDK 的 `allow_preview=True` 會啟用 <strong>代理程式範圍的用戶端</strong>; 但不會啟用 Copilot harness。此呼叫會產生模型用量費用。如果你在清理前中斷程序，請只刪除 Foundry 中列印出的範例代理程式。

## 2. 試用受管理的 Copilot harness (公開預覽)

使用一個 <strong>新的代理程式名稱</strong>: 在此預覽期間，你無法透過變更現有代理程式版本來新增或移除 harness。請先查看 [支援的區域和模型](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) 。部署必須支援推理和工具呼叫；不支援自帶模型的部署。此預覽不提供生產環境 SLA。

使用一個 <strong>現有的學習專案</strong> 和模型部署。安裝 [azd 和 Foundry 擴充功能](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)，登入 `azd auth login`，並在終端機中開啟 `managed-harness` 。為該 shell 啟用預覽：

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

在 Bash 中，使用 `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`。明確設定 azd 環境：它與儲存庫的 Python `.env`是分開的。將下方的佔位符替換為你現有的值。如果 `onboarding-checklist` 已在使用中，請在部署前將服務的 `name` 於 `azure.yaml` 改為一個新的名稱。

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

檢查已發佈的版本：其定義應包含 `kind: prompt`, `harness.type: microsoft_copilot_preview`，而 harness 工具組中只啟用檔案讀取和/寫入。範例不需要 shell、網絡存取、子代理程式或工具連線。

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

請在回應追蹤中查看檔案操作，而不只是相信它聲稱已寫入檔案。在 SDK 輸出中，這些操作是 `function_call` 例如 `create` 和 `view`，每項操作後面都會跟著一個 `function_call_output`。第二輪必須使用 <strong>相同的對話</strong>. 。新的對話會有獨立的工作區，無法看到該檔案；這並非持久文件儲存。在 SDK 程式碼中，請使用 <strong>代理程式的</strong> Responses 端點，並在每個請求中明確指定對話。此處不能以專案層級的 Responses 端點替代。

以文字讀回清單，與傳回可下載檔案並不相同。若要傳回產生的檔案或使用 Toolbox， <strong>代理程式身分</strong> 也需要在專案中具備 Foundry User 權限；只授予開發人員並不足夠。本實驗不需要這兩項功能。

完成後，在此範例的目錄中執行 `azd ai agent delete` 。請在確認提示中檢查目標名稱； <strong>切勿</strong> 刪除共用專案或資源群組。在指令碼中， `--no-prompt` 亦需要 `--force` 作為明確同意。請參閱 [使用 Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) 以了解目前的工具、檔案、身分及預覽限制。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->