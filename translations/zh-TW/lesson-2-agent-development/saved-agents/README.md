# 使用兩個 Foundry 提示執行環境，執行相同的入門任務

一個 [已儲存的提示代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) 在 Foundry 專案中有名稱和版本。Foundry 會執行其指示。這與第 2 課的 DevUI 範例不同；該範例由 Python 協調模型呼叫，也不同於 [第 4 課的代管代理程式](../../lesson-4-agentdeployment/README.md)，其中 Foundry 會執行 <strong>您的程式碼</strong>.

| 試試看 | 觀察重點 |
| --- | --- |
| [預設提示執行環境](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | 有版本的代理程式會回答檢查清單問題。不需要容器、自訂協調機制或 harness 工具。 |
| [Microsoft Copilot 工具框架 (預覽版)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 仍是提示代理程式。它可以將檢查清單寫入其受管理的工作區，並在下一回合讀取。不需要執行 Docker 映像或本機 harness。 |

## 1. 建立預設提示代理程式

安裝 [根目錄的 requirements](../../../../requirements.txt)，使用 `az login`，並將 [`.env.example`](../../../../.env.example) 複製到 `.env` （位於存放庫根目錄）。設定 `FOUNDRY_PROJECT_ENDPOINT` 和 `FOUNDRY_MODEL` 設為您的 <strong>專案</strong> 端點與 <strong>部署名稱</strong>. 您的身分需要具備 **Foundry User** 對該專案的存取權。

從存放庫根目錄執行：

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

尋找 `Created onboarding-…, version …` 後面接著非空的檢查清單。指令碼會建立名稱唯一的代理程式、開始對話、呼叫代理程式的 Responses 端點，並在結束時刪除對話和範例代理程式。SDK 的 `allow_preview=True` 會啟用 <strong>代理程式範圍的用戶端</strong>; 但不會啟用 Copilot 工具框架。此呼叫會產生模型用量。如果您在清理前中斷程序，請只刪除 Foundry 中列印出的範例代理程式。

## 2. 試用受管理的 Copilot 工具框架 (公開預覽版)

使用 <strong>新的代理程式名稱</strong>: 在此預覽期間，您無法透過變更現有代理程式版本來新增或移除工具框架。請先確認 [支援的區域和模型](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) 。部署必須支援推理和工具呼叫；不支援自備模型部署。此預覽沒有正式環境 SLA。

使用 <strong>現有的學習專案</strong> 和模型部署。安裝 [azd 和 Foundry 擴充功能](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)，使用 `azd auth login`，並在終端機中開啟 `managed-harness` 。在該 shell 中啟用預覽：

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

在 Bash 中使用 `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`。明確設定 azd 環境：它與存放庫的 Python `.env`不同。將下方的預留位置替換為您現有的值。如果 `onboarding-checklist` 已經在使用，請將服務的 `name` 在 `azure.yaml` 改成新的名稱再部署。

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

檢查已發佈的版本：其定義應包含 `kind: prompt`, `harness.type: microsoft_copilot_preview`，且 harness 工具集僅啟用檔案讀取/和寫入功能。範例不需要 shell、網頁存取、子代理程式或工具連線。

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

請查看回應追蹤中的檔案操作，而不只是代理程式聲稱已寫入檔案。在 SDK 輸出中，它們是 `function_call` 例如 `create` 和 `view`，每個項目後面都接著 `function_call_output`。第二回合必須使用 <strong>同一個對話</strong>. 新對話會取得獨立的工作區，無法看到該檔案；這不是持久性文件儲存空間。在 SDK 程式碼中，請使用代理程式的 <strong>代理程式的</strong> Responses 端點，並在每個要求中明確指定對話。此處不能以專案層級的 Responses 端點取代。

將檢查清單以文字讀回，與傳回可下載檔案不同。若要傳回產生的檔案或使用 Toolbox， <strong>代理程式身分</strong> 也需要在專案上具備 Foundry User 權限；只授予開發人員並不足夠。此實驗不需要這兩項功能。

完成後，請在此範例的目錄中執行 `azd ai agent delete` 。在確認提示中檢查目標名稱；請 <strong>不要</strong> 刪除共用專案或資源群組。在指令碼中， `--no-prompt` 也需要 `--force` 作為明確同意。請參閱 [使用 Copilot 工具框架](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) ，了解目前的工具、檔案、身分與預覽限制。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->