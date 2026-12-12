# 部署後

請確認您的代理程式版本已在 <strong>啟用</strong> Foundry portal 中，然後再開始
[Lesson 4 ChatKit 後端](../README.md#3-start-the-chatkit-backend)。建立版本會開始
佈建；無需另外執行 `start` 指令。

建議的 `azd` 路徑會將程式碼部署至一個 <strong>現有</strong> 專案。可選用的 `infra/`
Bicep 檔案只會佈建登錄檔和資源群組；它們並 <strong>不</strong> 會建立 Foundry
專案、指派登錄檔權限或部署代理程式程式碼。它們不會用於 `azure.yaml`.

完成後，請移除訓練代理程式版本及你建立的任何映像。刪除資源
群組，但僅限於該群組專供此練習使用時。請勿刪除共用的 Foundry 專案、模型
部署或員工向量儲存庫。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->