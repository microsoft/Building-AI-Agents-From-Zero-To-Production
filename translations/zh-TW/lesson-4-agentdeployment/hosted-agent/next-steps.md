# 部署後

請確認您的代理程式版本 <strong>處於作用中狀態</strong> 在 Foundry 入口網站中，然後再開始
[第 4 課 ChatKit 後端](../README.md#3-start-the-chatkit-backend)。建立版本會啟動
佈建作業；不需要另外執行 `start` 指令。

建議的 `azd` 部署路徑會將程式碼部署至 <strong>現有的</strong> 專案。選用的 `infra/`
Bicep 檔案只會佈建登錄和資源群組；它們 <strong>不會</strong> 建立 Foundry
專案、指派登錄權限或部署代理程式程式碼。這些檔案不會用於 `azure.yaml`.

完成後，請移除訓練用代理程式版本及您建立的任何映像。若要刪除資源
群組，請僅在其專供此練習使用時才刪除。請勿刪除共用的 Foundry 專案、模型
部署或員工向量存放區。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->