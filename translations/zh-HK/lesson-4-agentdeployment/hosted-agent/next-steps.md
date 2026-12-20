# 部署後

請確認你的代理程式版本為 <strong>作用中</strong> 狀態，並在啟動
[第 4 課 ChatKit 後端](../README.md#3-start-the-chatkit-backend)。建立版本即會開始
佈建；不需要另外的 `start` 指令。

建議的 `azd` 部署路徑會將程式碼部署至一個 <strong>現有的</strong> 專案。可選用的 `infra/`
Bicep 檔案只會佈建登錄檔和資源群組；它們不會 <strong>不</strong> 建立 Foundry
專案、指派登錄檔權限或部署代理程式程式碼。這些檔案不會用於 `azure.yaml`.

完成後，請移除訓練用代理程式版本及你建立的任何映像。只有在該資源
群組是專為此練習建立時，才刪除。請勿刪除共用的 Foundry 專案、模型
部署或員工向量儲存區。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->