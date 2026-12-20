# 回滾託管代理程式

託管代理程式版本不可變，而且版本號碼永不重用。因此，回滾是一項 <strong>路由變更</strong>: 將代理程式的端點指向最後一個正常運作的版本。無需重新建置或重新部署，而有問題的版本仍會保留，以供診斷。

> **狀態:** 已於 2026 年 12 月 10 日使用 azd 1.40.2 及 `azure.ai.agents` extension 1.3.1 驗證。Learn 有關託管代理程式 CI/CD 的部分指引標示為 **(預覽)**, 因此命令及輸出可能會變更。本操作手冊屬於 [課程 13](README.md).

## 開始之前

你需要準備三項資料：

- 代理程式的 <strong>名稱</strong> (即 `name` 在服務 `azure.yaml`) 及 <strong>服務名稱</strong> (位於 `services:`)。課程中兩者均為 `dev-onboarding` 。這些 `azd ai agent` 命令需要服務名稱。如果你提供的代理程式名稱與服務名稱不同，azd 會停止。以下請求 URL 使用代理程式名稱。 `no azure.ai.agent service named '<agent-name>' found in azure.yaml` 。
- 代理程式的 <strong>最後一個正常運作的版本號碼</strong>. 失敗執行的作業摘要會將其列為 `Previous version`。你亦可在 Foundry 入口網站中查看。
- 要修正的階段所用的 azd 環境，該環境以 `azd env new` 建立或以 `azd env select <environment>`選取，並已登入專案的認證。

## 1. 將端點固定至正常版本

除非版本選擇器另有指定，否則端點會提供最新版本。在 `azure.yaml`中的服務加入選擇器。使用固定的版本號碼、單一規則，並將 100% 流量導向該版本。azd 不會展開 `${VAR}` 此區塊中的參照。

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

管道的 <strong>還原至先前版本</strong> 步驟會在升級後的步驟失敗時自動執行相同操作，並發出警告。該步驟只會還原先前版本，絕不會刪除候選版本。

## 2. 檢查端點提供的版本

讀取選擇器設定。輸出必須顯示一條規則，指向正常版本，並承載 100% 流量：

```bash
azd ai agent endpoint show dev-onboarding -o json
```

然後透過實際請求確認。發出一個 <strong>不帶</strong> 工作階段的請求，因為工作階段一旦固定至某個版本，在其運算仍執行期間就會一直使用該版本。回應會在 `agent_reference.version`:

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

最後，按照管道的相同方式重播冒煙測試案例 ([課程的第 2 步](README.md#step-2-replay-the-smoke-cases))。這些請求不會指定版本，因此會測試客戶端所使用的路由。

## 3. 了解哪些使用者仍在使用有問題的版本

- <strong>新請求</strong> 會跟隨端點，因此更新成功後便會到達正常版本。
- <strong>固定至某個版本的工作階段</strong> 會繼續在該版本上執行。閒置逾時後 (預設為 15 分鐘) 該工作階段會改為使用端點所指向的版本。

## 4. 徹底修正問題

重新固定版本只能應急。找出原因後，請透過管道推出修正：

1. 在 `main`上還原或修正變更。接著，管道會部署一個 <strong>新的</strong> 版本，將正式環境固定至目前正在執行的版本，對候選版本進行冒煙測試，並在核准後將其升級。
2. 不要重新執行較舊提交的工作流程執行。若 `main` 已有較新的提交，其第一個步驟便會刻意停止，因此過時的執行絕不會覆寫較新的版本。
3. 在發佈記錄中記下版本號碼及原因 (即提取請求或問題)。手動重新固定不會儲存在 git 中，因為管道只會編輯 `azure.yaml` 執行程式副本中的檔案。

## 只將有問題的版本作為清理工作刪除

刪除版本並不等於回滾，因為這不會改變端點所提供的版本。端點安全地固定至所需版本，而且不再需要該版本後，才只刪除該版本：

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

若不使用 `--version`，此命令會刪除整個代理程式及其所有版本。 `--force` 會結束作用中的工作階段；使用 `--no-prompt`.

## 執行時，必須同意此操作。

| 路由無法切換時 | 症狀 | 可能原因 |
| --- | --- | --- |
| `endpoint update` 處理方法 | 要求你確認變更 `--force` azd 要求你同意一項重大變更。 | 略過確認。 `--force` 閱讀訊息，然後傳入 |
| `endpoint show` （如果該變更正是你打算進行的）。 | 仍然列出有問題的版本 `azure.yaml` 規則未有儲存至 | azd 讀取的 |
| 。 | 檢查你是否位於代理程式資料夾內，以及服務名稱是否相符，然後再次更新。 | 請求仍來自有問題的版本 |
| `azd ai agent show` 呼叫端正在使用固定至該版本的工作階段。 | 開始新工作階段，或等待閒置逾時。 `azd deploy` 失敗 | 它會讀取 `azd ai agent endpoint show`所寫入至 azd 環境的值，而此環境目前尚無任何值。 |
| 使用 | 。此方法適用於全新的環境。 | 管道沒有還原版本 |

## 失敗發生在升級之前，因此正式環境從未切換。

- [無需處理。檢查端點以確認即可。/另請參閱](README.md)
- [課程 13：使用 CI](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [CD 發佈代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->