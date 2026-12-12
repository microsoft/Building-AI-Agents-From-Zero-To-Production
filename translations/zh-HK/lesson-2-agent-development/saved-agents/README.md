# 使用兩個 Foundry 提示執行環境執行相同的入門任務

一個 [已儲存的提示代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) 在你的 Foundry 專案中有名稱和版本。Foundry 會執行其指示。這與 Lesson 2 的 DevUI 範例不同，該範例由 Python 編排模型呼叫；也與 [Lesson 4 的代管代理程式](../../lesson-4-agentdeployment/README.md)不同，後者由 Foundry 執行 <strong>你的程式碼</strong>.

| 試試這個 | 留意事項 |
| --- | --- |
| [預設提示執行環境](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | 有版本的代理程式會回答清單問題。無需容器、自訂編排或 harness 工具。 |
| [Microsoft Copilot 執行框架 (預覽版)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 仍然是提示代理程式。它可以將清單寫入其受管理的工作區，並在下一回合讀取清單。無需執行 Docker 映像或本機 harness。 |

## 1. 建立預設提示代理程式

安裝 [根目錄 requirements](../../../../requirements.txt)，登入 `az login`，然後將 [`.env.example`](../../../../.env.example) 複製到 `.env` 存放庫根目錄中的。設定 `FOUNDRY_PROJECT_ENDPOINT` 和 `FOUNDRY_MODEL` 為你的 <strong>專案</strong> 端點和 <strong>部署名稱</strong>. 你的身分需要具備該專案的 **Foundry User** 存取權。

在存放庫根目錄中執行：

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

留意 `Created onboarding-…, version …` 後面接着非空白的清單。指令碼會建立一個名稱唯一的代理程式、開始交談、呼叫代理程式的 Responses 端點，並在結束時刪除交談和範例代理程式。SDK 的 `allow_preview=True` 會啟用 <strong>代理程式範圍的用戶端</strong>; 但不會啟用 Copilot harness。此呼叫會產生模型用量費用。如果你在清理前中斷程序，請只刪除 Foundry 中列印出的範例代理程式。

## 2. 試用受管理的 Copilot harness (公開預覽版)

使用一個 <strong>新的代理程式名稱</strong>: 在此預覽期間，你不能透過變更現有代理程式版本來新增或移除 harness。請先查看 [支援的區域和模型](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) 。部署必須支援推理和工具呼叫；不支援自備模型部署。此預覽版沒有生產服務等級協議。

使用一個 <strong>現有的學習專案</strong> 和模型部署。安裝 [azd 和 Foundry 擴充功能](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)，登入 `azd auth login`，然後在終端機中開啟 `managed-harness` 。為該 Shell 啟用預覽版：

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

在 Bash 中，使用 `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`。明確設定 azd 環境：它與存放庫的 Python `.env`分開。將以下預留位置替換為你現有的值。如果 `onboarding-checklist` 已在使用，請在部署前將服務的 `name` 於 `azure.yaml` 改為一個新的名稱。

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

檢查已發佈的版本：其定義應包含 `kind: prompt`, `harness.type: microsoft_copilot_preview`，而且 harness 工具集只啟用檔案讀取/和寫入。此範例不需要 Shell、網絡存取、子代理程式或工具連線。

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

請查看回應追蹤中的檔案操作，而不只是代理程式聲稱已寫入檔案。在 SDK 輸出中，這些操作是 `function_call` 例如 `create` 和 `view`等項目，每項後面都接着一個 `function_call_output`。第二回合必須使用 <strong>同一個交談</strong>. 新的交談會取得獨立工作區，無法看到該檔案；這並非持久文件儲存方式。在 SDK 程式碼中，請使用代理程式的 <strong>和</strong> Responses 端點，並在每個要求中明確指定交談。此處不能以專案層級的 Responses 端點代替。

以文字讀回清單，與傳回可下載檔案並不相同。若要傳回產生的檔案或使用 Toolbox， <strong>代理程式身分</strong> 也需要在專案中具備 Foundry User 權限；只授予開發人員權限並不足夠。本實驗不需要這兩種功能。

完成後，請在此範例的目錄中執行 `azd ai agent delete` 。請在確認提示中檢查目標名稱； <strong>不要</strong> 刪除共用專案或資源群組。在指令碼中， `--no-prompt` 亦需要 `--force` 作為明確同意。請參閱 [使用 Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) 了解目前的工具、檔案、身分和預覽版限制。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->