# After deployment

Check that your agent version is **active** in the Foundry portal before starting the
[Lesson 4 ChatKit backend](../README.md#3-start-the-chatkit-backend). Creating a version starts
provisioning; there is no separate `start` command.

The recommended `azd` path deploys code to an **existing** project. The optional `infra/`
Bicep files provision only a registry and resource group; they do **not** create a Foundry
project, assign registry permissions or deploy agent code. They are not used by `azure.yaml`.

When finished, remove the training agent versions and any images you created. Delete a resource
group only if it was dedicated to this exercise. Do not delete a shared Foundry project, model
deployment or employee vector store.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->