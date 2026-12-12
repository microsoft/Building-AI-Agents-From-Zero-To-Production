# Reverter um agente hospedado

Uma versão de agente hospedado é imutável, e os números de versão nunca são reutilizados. Portanto, uma reversão é uma **alteração de roteamento**: que aponta o endpoint do agente para a última versão válida. Nada é recompilado nem reimplantado, e a versão com problema continua disponível para diagnóstico.

> **Status:** verificado em 10 de dezembro de 2026 com azd 1.40.2 e a `azure.ai.agents` extensão 1.3.1. Partes das orientações do Learn para CI de agentes hospedados/CD estão marcadas como **(versão prévia)**, por isso, os comandos e a saída podem mudar. Este runbook faz parte da [Lição 13](README.md).

## Antes de começar

Você precisa de três coisas:

- O **nome do agente** (o `name` do serviço em `azure.yaml`) e o **nome do serviço** (a chave em `services:`). Na lição, eles são `dev-onboarding` para ambos. Os `azd ai agent` comandos usam o nome do serviço. O azd é interrompido com `no azure.ai.agent service named '<agent-name>' found in azure.yaml` quando você informa um nome de agente diferente do nome do serviço. Os URLs de solicitação abaixo usam o nome do agente.
- O **número da última versão válida**. O resumo do trabalho da execução com falha a lista como `Previous version`. Você também pode encontrá-la no portal do Foundry.
- O ambiente azd do estágio que você está corrigindo, criado com `azd env new` ou selecionado com `azd env select <environment>`, e credenciais conectadas para o projeto.

## 1. Fixe o endpoint na versão válida

O endpoint atende à versão mais recente, a menos que um seletor de versão especifique outra coisa. Adicione um seletor ao serviço em `azure.yaml`. Use um número de versão literal, uma única regra e 100 por cento do tráfego. O azd não expande referências `${VAR}` dentro deste bloco.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Aplique a alteração. Isso não cria uma nova versão:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

A etapa **Restaurar a versão anterior** do pipeline faz a mesma coisa automaticamente quando uma etapa posterior à promoção falha e emite um aviso. Essa etapa restaura apenas a versão anterior. Ela nunca exclui a versão candidata.

## 2. Verifique o que o endpoint atende

Leia o seletor para confirmar. A saída deve mostrar uma regra, para a versão válida, com 100 por cento:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Em seguida, confirme com uma solicitação real. Envie uma **sem** uma sessão, porque uma sessão fixada em uma versão permanece nessa versão enquanto a computação dela estiver em execução. A resposta informa a versão que respondeu em `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Por fim, repita os casos de teste de fumaça da mesma forma que o pipeline faz ([Etapa 2 da lição](README.md#step-2-replay-the-smoke-cases)). Eles não enviam uma versão, então testam a rota usada pelos seus clientes.

## 3. Entenda quem ainda está na versão com problema

- **As novas solicitações** seguem o endpoint e, portanto, chegam à versão válida assim que a atualização é concluída.
- **As sessões fixadas em uma versão** continuam em execução nela. Após o tempo limite de inatividade (15 minutos por padrão) essa sessão passa a usar a versão do endpoint ao ser retomada.

## 4. Corrija de vez

Fixar novamente é uma solução provisória. Quando souber a causa, envie a correção pelo pipeline:

1. Reverta ou corrija a alteração em `main`. Em seguida, o pipeline implanta uma versão **nova** , fixa a produção na versão que estiver ativa, testa a versão candidata com testes de fumaça e a promove após a aprovação.
2. Não execute novamente o fluxo de trabalho de uma execução de commit antigo. A primeira etapa é interrompida intencionalmente quando `main` tem um commit mais recente, para que uma execução desatualizada nunca possa substituir uma versão mais recente.
3. Registre o número da versão e o motivo no registro da versão (na solicitação de pull ou em um issue). Uma nova fixação manual não é armazenada no git, porque o pipeline edita `azure.yaml` apenas na cópia do executor.

## Exclua uma versão com problema apenas como limpeza

Excluir uma versão não é uma reversão, porque isso não altera o que o endpoint atende. Quando o endpoint estiver fixado com segurança e a versão não for mais necessária, exclua apenas essa versão:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sem `--version`, o comando exclui o agente inteiro e todas as suas versões. `--force` encerra as sessões ativas e é necessário como consentimento quando você executa com `--no-prompt`.

## Quando a rota não muda

| Sintoma | Causa provável | O que fazer |
| --- | --- | --- |
| `endpoint update` solicita que você confirme uma alteração | O azd solicita consentimento para uma alteração que causa incompatibilidade. `--force` ignora a confirmação. | Leia a mensagem e, em seguida, passe `--force` se a alteração for a que você pretende fazer. |
| `endpoint show` ainda lista a versão com problema | A regra não foi salva no `azure.yaml` que o azd leu. | Verifique se você está na pasta do agente e se o nome do serviço corresponde; em seguida, atualize novamente. |
| As solicitações ainda vêm da versão com problema | O chamador está usando uma sessão fixada nessa versão. | Inicie uma nova sessão ou aguarde o tempo limite de inatividade. |
| `azd ai agent show` falha | Ele lê valores que `azd deploy` grava no ambiente azd, e este ambiente ainda não tem nenhum. | Use `azd ai agent endpoint show`. Funciona em um ambiente novo. |
| O pipeline não restaurou a versão | A falha ocorreu antes da promoção, então a produção nunca foi alterada. | Não é necessário fazer nada. Verifique o endpoint para ter certeza. |

## Veja também

- [Lição 13: Envie agentes com CI/CD](README.md)
- [Gerenciar agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promover agentes hospedados para produção com a CLI do Azure Developer](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->