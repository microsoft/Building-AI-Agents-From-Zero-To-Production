# Após a implantação

Verifique se a versão do seu agente está **ativa** no portal do Foundry antes de iniciar o
[backend do ChatKit da Lição 4](../README.md#3-start-the-chatkit-backend). Criar uma versão inicia
o provisionamento; não há um `start` comando separado.

O `azd` caminho recomendado implanta código em um **existente** projeto. O opcional `infra/`
Os arquivos Bicep provisionam apenas um registro e um grupo de recursos; eles **não** criam um projeto do Foundry
, não atribuem permissões ao registro nem implantam código do agente. Eles não são usados por `azure.yaml`.

Ao terminar, remova as versões do agente de treinamento e quaisquer imagens que você criou. Exclua um grupo de
recursos somente se ele foi dedicado a este exercício. Não exclua um projeto compartilhado do Foundry, uma implantação de modelo
ou um armazenamento vetorial de funcionários.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->