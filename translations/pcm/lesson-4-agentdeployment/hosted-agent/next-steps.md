# After dem deploy am

Make sure say your agent version dey **active** for the Foundry portal before you start the
[Lesson 4 ChatKit backend](../README.md#3-start-the-chatkit-backend). Creating version go start
provisioning; no separate `start` command.

Di one wey dem recommend `azd` path dey deploy code go one **wey don dey** project. Di optional `infra/`
Bicep files dey provision only one registry and resource group; dem **no** create one Foundry
project, assign permission for registry or deploy agent code. Dem no dey use dem for `azure.yaml`.

When you don finish, remove the training agent versions and any images wey you create. Delete one resource
group only if dem dedicate am for this exercise. No delete any shared Foundry project, model
deployment or employee vector store.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->