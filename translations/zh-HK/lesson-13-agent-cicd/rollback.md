# 回滾託管代理程式

託管代理程式版本不可變，而且版本號碼永不重用。因此，回滾就是一項 <strong>路由變更</strong>: 將代理程式的端點指向上一個正常運作的版本。不會重新建置或重新部署，而有問題的版本仍會保留以供診斷。

> **狀態:** 於 2026 年 12 月 10 日使用 azd 1.40.2 及 `azure.ai.agents` 擴充功能 1.3.1 檢查。Learn 指南中關於託管代理程式 CI/CD 的部分標示為 **(預覽)**, 因此命令和輸出可能會有變更。本操作手冊屬於 [課程 13](README.md).

## 開始之前

你需要準備三項資料：

- 代理程式的 <strong>名稱</strong> (該 `name` 服務 `azure.yaml`) 以及 <strong>服務名稱</strong> (在 `services:`)底下的鍵。在課程中，兩者都是 `dev-onboarding` 。命令會使用服務名稱。若你提供的代理程式名稱與服務名稱不同，azd 會停止並顯示 `azd ai agent` 。以下的請求 URL 使用代理程式名稱。 `no azure.ai.agent service named '<agent-name>' found in azure.yaml` 。
- 上一個正常運作的 <strong>版本號碼</strong>. 失敗執行作業的工作摘要會列出該版本為 `Previous version`。你亦可以在 Foundry 入口網站中查看。
- 用於你正要修正的階段、以 `azd env new` 建立或以 `azd env select <environment>`選取的 azd 環境，以及已登入專案的認證。

## 1. 將端點固定至正常運作的版本

除非版本選取器另有指定，否則端點會提供最新版本。在 `azure.yaml`中的服務加入選取器。請使用明確的版本號碼、單一規則，以及 100% 流量。azd 不會展開此區塊中的 `${VAR}` 參照。

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

套用設定。這不會建立新版本：

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

管道中的 <strong>還原上一個版本</strong> 步驟會在升級後的步驟失敗時自動執行相同操作，並發出警告。該步驟只會還原上一個版本，絕不會刪除候選版本。

## 2. 檢查端點提供的版本

讀取選取器的設定。輸出必須顯示一項規則，指向正常運作的版本，流量為 100%：

```bash
azd ai agent endpoint show dev-onboarding -o json
```

然後透過實際請求確認。發送一個 <strong>不帶</strong> 工作階段的請求，因為工作階段一旦固定至某個版本，只要其運算資源仍在執行，就會一直使用該版本。回應會在 `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

最後，按照管道的做法重播冒煙測試案例 ([課程的步驟 2](README.md#step-2-replay-the-smoke-cases))。這些請求不會指定版本，因此會測試用戶端實際使用的路由。

## 3. 了解仍在使用有問題版本的對象

- <strong>新的請求</strong> 會跟隨端點，因此更新成功後便會送到正常運作的版本。
- <strong>固定至某個版本的工作階段</strong> 會繼續在該版本上執行。閒置逾時後 (預設為 15 分鐘) 這類工作階段會在端點所指向的版本上恢復執行。

## 4. 徹底修正問題

重新固定版本只是權宜之計。找出原因後，請透過管道發布修正：

1. 在 `main`上還原或修正變更。之後管道會部署一個 <strong>新</strong> 版本，將正式環境固定至目前正在使用的版本，對候選版本進行冒煙測試，並在核准後升級該版本。
2. 請勿重新執行較舊提交的工作流程執行作業。其第一個步驟會在 `main` 已有較新的提交時刻意停止，因此過時的執行作業永遠不會覆寫較新的發布版本。
3. 在發布記錄中寫下版本號碼和原因 (（提取要求或問題）)。手動重新固定的設定不會儲存在 git 中，因為管道只會編輯 `azure.yaml` 執行器副本中的內容。

## 只在清理時刪除有問題的版本

刪除版本並不等於回滾，因為這不會改變端點提供的版本。端點安全地固定至指定版本，而且不再需要該版本後，才刪除該版本：

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

若不加上 `--version`，該命令會刪除整個代理程式及其所有版本。 `--force` 會結束作用中的工作階段，而在使用 `--no-prompt`.

## 時，這是必須提供的同意。

| 路由無法切換時 | 徵狀 | 可能原因 |
| --- | --- | --- |
| `endpoint update` 處理方法 | 要求你確認變更 `--force` azd 要求你同意一項重大變更。 | 會略過確認步驟。 `--force` 先閱讀訊息，若這是你打算進行的變更，再傳入 |
| `endpoint show` 仍列出有問題的版本 | 規則沒有儲存在 `azure.yaml` azd 讀取的設定中。 | 確認你位於代理程式資料夾中，而且服務名稱相符，然後再次更新。 |
| 請求仍由有問題的版本提供 | 呼叫端正在使用固定至該版本的工作階段。 | 開始新的工作階段，或等待閒置逾時。 |
| `azd ai agent show` 失敗 | 它會讀取 `azd deploy` 寫入 azd 環境的值，但此環境目前尚無任何值。 | 請使用 `azd ai agent endpoint show`。這適用於全新的環境。 |
| 管道沒有還原版本 | 失敗發生在升級之前，因此正式環境從未切換。 | 無需處理。請檢查端點以確認情況。 |

## 另請參閱

- [課程 13：使用 CI/CD 發布代理程式](README.md)
- [管理託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [使用 Azure Developer CLI 將託管代理程式升級至正式環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->