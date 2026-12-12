# Após a implantação

Confira se a versão do seu agente está **ativa** no portal Foundry antes de iniciar o
[backend do ChatKit da Lição 4](../README.md#3-start-the-chatkit-backend). A criação de uma versão inicia
o provisionamento; não há um `start` comando separado.

A abordagem recomendada com `azd` implanta código em um **existente** projeto. Os arquivos opcionais `infra/`
Os arquivos Bicep provisionam apenas um registro e um grupo de recursos; eles **não** criam um projeto do
Foundry, atribuem permissões ao registro ou implantam código do agente. Eles não são usados por `azure.yaml`.

Quando terminar, remova as versões do agente de treinamento e quaisquer imagens que você criou. Exclua um
grupo de recursos somente se ele tiver sido dedicado a este exercício. Não exclua um projeto Foundry compartilhado nem uma implantação de modelo
ou um armazenamento vetorial de funcionários.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->