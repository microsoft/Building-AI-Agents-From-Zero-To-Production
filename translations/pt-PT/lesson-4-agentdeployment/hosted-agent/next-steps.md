# Após a implementação

Verifique se a versão do seu agente está **ativa** no portal do Foundry antes de iniciar o
[backend do ChatKit da Lição 4](../README.md#3-start-the-chatkit-backend). A criação de uma versão inicia
o aprovisionamento; não existe um comando `start` separado.

O método recomendado com `azd` permite implementar código num **existente** . Os ficheiros Bicep opcionais `infra/`
aprovisionam apenas um registo e um grupo de recursos; estes **não** criam um projeto do Foundry
nem atribuem permissões ao registo nem implementam código do agente. Não são utilizados por `azure.yaml`.

Quando terminar, remova as versões do agente de formação e quaisquer imagens que tenha criado. Elimine um grupo de recursos
apenas se tiver sido dedicado a este exercício. Não elimine um projeto Foundry partilhado, uma implementação de modelo
ou um armazenamento vetorial de funcionários.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->