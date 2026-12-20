# 部署後

請在 Foundry 入口網站確認您的代理程式版本 <strong>已啟用</strong> 後再啟動
[第 4 課 ChatKit 後端](../README.md#3-start-the-chatkit-backend)。建立版本會開始
佈建作業；不需要另外執行 `start` 指令。

建議的 `azd` 路徑會將程式碼部署至 <strong>現有</strong> 專案。選用的 `infra/`
Bicep 檔案只會佈建登錄和資源群組；不會 <strong>建立</strong> Foundry
專案、指派登錄權限或部署代理程式程式碼。這些檔案不會由 `azure.yaml`.

完成後，請移除訓練用代理程式版本及您建立的任何映像。只有在資源
群組專供此練習使用時，才刪除該群組。請勿刪除共用的 Foundry 專案或模型
部署或員工向量存放區。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->