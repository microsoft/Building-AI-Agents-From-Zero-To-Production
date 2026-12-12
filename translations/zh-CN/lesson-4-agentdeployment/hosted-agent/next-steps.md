# 部署后

请在 Foundry 门户中确认你的代理版本处于 <strong>活动状态</strong> ，然后再启动
[第 4 课 ChatKit 后端](../README.md#3-start-the-chatkit-backend)。创建版本会开始
预配；不存在单独的 `start` 命令。

推荐的 `azd` 路径会将代码部署到一个 <strong>现有的</strong> 项目。可选的 `infra/`
Bicep 文件仅预配注册表和资源组；它们并 <strong>不</strong> 创建 Foundry
项目、分配注册表权限或部署代理代码。它们不会用于 `azure.yaml`.

完成后，删除训练代理版本以及你创建的任何映像。仅在专用于此练习时才删除一个资源
组。不要删除共享的 Foundry 项目、模型
部署或员工向量存储。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->