# 回復代管代理程式

代管代理程式的版本不可變更，且版本號永不重複使用。因此，回復實際上是一次 <strong>路由變更</strong>: 將代理程式的端點指向上一個正常運作的版本。不會重新建置或重新部署，而有問題的版本仍會保留供診斷使用。

> **狀態:** 截至 2026 年 12 月 10 日，使用 azd 1.40.2 和 `azure.ai.agents` extension 1.3.1。Learn 中有些關於代管代理程式 CI/CD 的指引標示為 **(預覽)**, 因此命令和輸出可能會變動。本操作手冊屬於 [第 13 課](README.md).

## 開始之前

你需要準備三項資訊：

- 代理程式 <strong>名稱</strong> (服務的 `name` 欄位（位於 `azure.yaml`) ，以及 <strong>服務名稱</strong> (位於 `services:`)底下的索引鍵。在課程中，兩者分別是 `dev-onboarding` 兩者皆為。這些 `azd ai agent` 命令使用服務名稱。azd 會因 `no azure.ai.agent service named '<agent-name>' found in azure.yaml` 而停止；若提供的代理程式名稱與服務名稱不同，就會發生這種情況。下方的要求 URL 使用代理程式名稱。
- 上一個正常運作版本的 <strong>版本號</strong>. 失敗執行的作業摘要會將它列為 `Previous version`。你也可以在 Foundry 入口網站中查看。
- 用於你要修正之階段的 azd 環境，該環境是使用 `azd env new` 建立或使用 `azd env select <environment>`選取，並且已登入專案的認證。

## 1. 將端點固定至正常版本

除非版本選取器另有指定，否則端點會提供最新版本。在 `azure.yaml`中的服務設定加入選取器。使用明確的版本號、單一規則，以及 100% 的流量。azd 不會展開 `${VAR}` 此區塊中的參照。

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

管線的 <strong>還原上一個版本</strong> 步驟會在升級後的步驟失敗時自動執行相同操作，並發出警告。該步驟只會還原上一個版本，絕不會刪除候選版本。

## 2. 檢查端點提供的版本

讀回選取器設定。輸出必須顯示一條規則，指向正常版本，且流量占比為 100%：

```bash
azd ai agent endpoint show dev-onboarding -o json
```

接著，透過實際要求確認。傳送一個 <strong>不帶</strong> 工作階段的要求，因為固定至某個版本的工作階段會在其運算資源執行期間持續使用該版本。回應中的 `agent_reference.version`:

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

最後，按照管線的做法重播冒煙測試案例，詳見課程的 ([第 2 步](README.md#step-2-replay-the-smoke-cases))。這些測試不會指定版本，因此會測試用戶端實際使用的路由。

## 3. 了解仍有哪些工作階段使用有問題的版本

- <strong>新的要求</strong> 會遵循端點，因此更新成功後就會送到正常版本。
- <strong>固定至某個版本的工作階段</strong> 會繼續在該版本上執行。閒置逾時後 (預設為 15 分鐘) 這類工作階段恢復時就會使用端點所指向的版本。

## 4. 徹底修正問題

重新固定版本只是權宜之計。找出原因後，請透過管線發布修正：

1. 在 `main`上還原或修正變更。接著，管線會部署 <strong>新的</strong> 版本，將正式環境固定至目前正在使用的版本，對候選版本執行冒煙測試，並在核准後升級該版本。
2. 請勿重新執行較舊認可的工作流程執行。若 `main` 已有較新的認可，工作流程的第一個步驟就會刻意停止，因此過時的執行絕不會覆寫較新的發布版本。
3. 在發布紀錄中記下版本號和原因 (（提取要求或問題）)。手動重新固定的設定不會儲存在 git 中，因為管線只會在執行器的副本中編輯 `azure.yaml` 。

## 僅將有問題的版本刪除作為清理工作

刪除版本不算回復，因為這不會改變端點提供的版本。端點安全地固定至其他版本，且不再需要該版本後，只刪除該版本：

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

若未使用 `--version`，此命令會刪除整個代理程式及其所有版本。 `--force` 會結束作用中的工作階段，而且搭配 `--no-prompt`.

## 執行時必須提供同意。

| 症狀 | 可能原因 | 處理方式 |
| --- | --- | --- |
| `endpoint update` 要求你確認變更 | azd 要求你同意一項重大變更。 `--force` 略過確認。 | 閱讀訊息，然後傳入 `--force` （如果這是你打算進行的變更）。 |
| `endpoint show` 仍列出有問題的版本 | 規則沒有儲存至 azd 讀取的 `azure.yaml` 設定中。 | 確認你位於代理程式資料夾中，且服務名稱相符，然後再次更新。 |
| 要求仍由有問題的版本提供 | 呼叫端使用了固定至該版本的工作階段。 | 開始新的工作階段，或等待閒置逾時。 |
| `azd ai agent show` 失敗 | 它會讀取 `azd deploy` 寫入 azd 環境的值，但此環境目前還沒有任何值。 | 請使用 `azd ai agent endpoint show`。這適用於全新的環境。 |
| 管線沒有還原版本 | 失敗發生在升級之前，因此正式環境從未切換。 | 不需要採取任何動作。確認端點即可。 |

## 另請參閱

- [第 13 課：使用 CI/CD 發布代理程式](README.md)
- [管理代管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [使用 Azure Developer CLI 將代管代理程式升級至正式環境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->