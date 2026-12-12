# 回滾代管代理程式

代管代理程式版本不可變，版本號碼亦不會重複使用。因此，回滾其實是一次 <strong>路由變更</strong>: 將代理程式的端點指向上一個正常運作的版本。過程中不會重新建置或重新部署，而有問題的版本仍會保留，以供診斷。

> **狀態:** 於 2026 年 12 月 10 日使用 azd 1.40.2 及 `azure.ai.agents` 擴充功能 1.3.1 檢查。Learn 中有關代管代理程式 CI/CD 的部分指南標示為 **(預覽)**, 因此指令及輸出可能會變更。本操作手冊屬於 [課程 13](README.md).

## 開始之前

你需要準備三項資料：

- 該 <strong>代理程式名稱</strong> (服務中的 `name` 欄位 `azure.yaml`) 及 <strong>服務名稱</strong> (位於 `services:`)。課程中的設定值如下： `dev-onboarding` 。兩者的值相同。以下 `azd ai agent` 指令會使用服務名稱。azd 遇到 `no azure.ai.agent service named '<agent-name>' found in azure.yaml` 時會停止，因為你提供的代理程式名稱與服務名稱不同。以下的要求 URL 會使用代理程式名稱。
- 該 <strong>上一個正常運作的版本號碼</strong>. 失敗執行的作業摘要會列出此版本號碼： `Previous version`。你亦可以在 Foundry 入口網站中查看。
- 用於你要修正的階段、以 `azd env new` 建立或選取的 azd 環境 `azd env select <environment>`，以及已登入專案的憑證。

## 1. 將端點固定至正常運作的版本

除非版本選擇器另有指定，否則端點會提供最新版本。在服務的 `azure.yaml`中加入選擇器。請使用明確的版本號碼、單一規則，以及 100% 的流量。azd 不會展開此區塊中的 `${VAR}` 參照。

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

管線的 <strong>還原上一個版本</strong> 步驟會在升級後的步驟失敗時自動執行相同操作，並發出警告。該步驟只會還原上一個版本，不會刪除候選版本。

## 2. 檢查端點提供的版本

讀取選擇器的設定。輸出必須顯示一條規則，指向正常運作的版本，並承載 100% 的流量：

```bash
azd ai agent endpoint show dev-onboarding -o json
```

然後透過實際要求確認。傳送一個 <strong>不帶</strong> 工作階段的要求，因為工作階段一旦固定至某個版本，在其運算資源執行期間便會一直使用該版本。回應會在 `agent_reference.version`:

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

最後，按照管線的相同方式重播冒煙測試案例 ([課程第 2 步](README.md#step-2-replay-the-smoke-cases))。這些要求不會指定版本，因此會測試用戶端實際使用的路由。

## 3. 了解仍在使用有問題版本的對象

- <strong>新的要求</strong> 會遵循端點，因此更新成功後便會送往正常運作的版本。
- <strong>固定至某個版本的工作階段</strong> 會繼續使用該版本。閒置逾時後 (預設為 15 分鐘) ，這類工作階段恢復時便會使用端點所指定的版本。

## 4. 徹底修正問題

重新固定版本只是權宜之計。找出原因後，請透過管線推出修正：

1. 在 `main`上還原或修正變更。然後管線會部署 <strong>新</strong> 版本，將正式環境固定至目前正在使用的版本，對候選版本進行冒煙測試，並在獲得核准後升級。
2. 請勿重新執行較舊提交的工作流程執行。其第一個步驟會在 `main` 有較新的提交時刻意停止，因此過時的執行永遠不會覆寫較新的發佈版本。
3. 在發佈記錄中寫下版本號碼及原因 (拉取要求或議題)。手動重新固定版本不會儲存在 git 中，因為管線只會修改 `azure.yaml` 執行器副本中的檔案。

## 只在清理時刪除有問題的版本

刪除版本並不等於回滾，因為這不會變更端點提供的版本。端點安全地固定至某個版本，而且不再需要該版本後，請只刪除該版本：

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

若不加 `--version`，該指令便會刪除整個代理程式及其所有版本。 `--force` 會結束使用中的工作階段；使用 `--no-prompt`.

## 執行時，這是必須提供的確認同意。

| 症狀 | 可能原因 | 處理方法 |
| --- | --- | --- |
| `endpoint update` 要求你確認變更 | azd 要求你同意一項重大變更。 `--force` 略過確認步驟。 | 閱讀訊息，然後加入 `--force` ，前提是該變更確實是你要執行的變更。 |
| `endpoint show` 仍列出有問題的版本 | 規則沒有儲存至 `azure.yaml` azd 讀取的設定檔。 | 確認你位於代理程式資料夾中，而且服務名稱相符，然後再次更新。 |
| 要求仍然來自有問題的版本 | 呼叫端使用了固定至該版本的工作階段。 | 開始新的工作階段，或等待閒置逾時。 |
| `azd ai agent show` 失敗 | 它會讀取由 `azd deploy` 寫入 azd 環境的值，而此環境尚未包含任何值。 | 使用 `azd ai agent endpoint show`。此方法適用於全新的環境。 |
| 管線沒有還原版本 | 失敗發生在升級之前，因此正式環境從未切換。 | 無需處理。請檢查端點以確認。 |

## 另請參閱

- [課程 13：透過 CI/CD 發佈代理程式](README.md)
- [管理代管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [使用 Azure Developer CLI 將代管代理程式升級至正式環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->