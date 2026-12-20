# Reverter um agente hospedado

A versão de um agente hospedado é imutável, e os números de versão nunca são reutilizados. Portanto, uma reversão é uma **alteração de roteamento**: que aponta o endpoint do agente para a última versão estável. Nada é recompilado nem reimplantado, e a versão com problema continua disponível para diagnóstico.

> **Status:** verificado em 10 de dezembro de 2026 com azd 1.40.2 e a `azure.ai.agents` extensão 1.3.1. Partes das orientações do Learn para CI/CD de agentes hospedados estão marcadas como **(versão prévia)**, por isso, os comandos e as saídas podem mudar. Este procedimento faz parte da [Lição 13](README.md).

## Antes de começar

Você precisa de três coisas:

- O **nome do agente** (o `name` do serviço em `azure.yaml`) e o **nome do serviço** (a chave em `services:`). Na lição, eles são `dev-onboarding` para ambos. Os `azd ai agent` comandos usam o nome do serviço. O azd para com `no azure.ai.agent service named '<agent-name>' found in azure.yaml` quando você informa um nome de agente diferente do nome do serviço. Os URLs de solicitação abaixo usam o nome do agente.
- O **número da última versão estável**. O resumo do job da execução com falha o lista como `Previous version`. Você também pode consultá-lo no portal do Foundry.
- O ambiente azd do estágio que você está corrigindo, criado com `azd env new` ou selecionado com `azd env select <environment>`, e credenciais autenticadas para o projeto.

## 1. Fixe o endpoint na versão estável

O endpoint atende à versão mais recente, a menos que um seletor de versão indique o contrário. Adicione um seletor ao serviço em `azure.yaml`. Use um número de versão literal, uma única regra e 100% do tráfego. O azd não expande `${VAR}` referências dentro deste bloco.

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

A etapa do pipeline **Restaurar a versão anterior** faz a mesma coisa automaticamente quando uma etapa após a promoção falha e informa um aviso. Essa etapa apenas restaura a versão anterior. Ela nunca exclui a versão candidata.

## 2. Verifique o que o endpoint atende

Consulte novamente o seletor. A saída deve mostrar uma única regra, para a versão estável, com 100% do tráfego:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Em seguida, confirme com uma solicitação real. Envie uma **sem** sessão, pois uma sessão fixada em uma versão permanece nessa versão enquanto a computação dela estiver em execução. A resposta informa a versão que respondeu em `agent_reference.version`:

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

Por fim, execute novamente os casos de teste de fumaça da mesma forma que o pipeline faz ([na Etapa 2 da lição](README.md#step-2-replay-the-smoke-cases)). Eles não enviam uma versão, então testam a rota que seus clientes usam.

## 3. Entenda quem ainda está na versão com problema

- **As novas solicitações** seguem o endpoint, então chegam à versão estável assim que a atualização é concluída.
- **As sessões fixadas em uma versão** continuam em execução nela. Após o tempo limite de inatividade (15 minutos por padrão) uma sessão assim é retomada na versão do endpoint.

## 4. Corrija o problema de vez

Fixar novamente a versão é uma solução temporária. Quando souber a causa, envie a correção pelo pipeline:

1. Reverta ou corrija a alteração em `main`. O pipeline então implanta uma versão **nova** , fixa a produção na versão que estiver ativa no momento, executa testes de fumaça na candidata e a promove após a aprovação.
2. Não execute novamente o fluxo de trabalho de uma execução antiga do commit. A primeira etapa é interrompida intencionalmente quando `main` há um commit mais recente, para que uma execução desatualizada nunca possa substituir uma versão mais recente.
3. Registre o número da versão e o motivo no registro de lançamento (na solicitação de pull ou em uma issue). Uma nova fixação manual não é registrada no git, porque o pipeline altera `azure.yaml` somente na cópia do executor.

## Exclua uma versão com problema apenas como limpeza

Excluir uma versão não é uma reversão, porque isso não altera o que o endpoint atende. Depois que o endpoint estiver fixado com segurança e a versão não for mais necessária, exclua somente essa versão:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sem `--version`, o comando exclui todo o agente e todas as suas versões. `--force` encerra as sessões ativas e é necessário como consentimento quando você executa com `--no-prompt`.

## Quando a rota não muda

| Sintoma | Causa provável | O que fazer |
| --- | --- | --- |
| `endpoint update` solicita que você confirme uma alteração | O azd pede consentimento para uma alteração incompatível. `--force` ignora a confirmação. | Leia a mensagem e, em seguida, passe `--force` se a alteração for a que você pretende fazer. |
| `endpoint show` ainda lista a versão com problema | A regra não foi salva no `azure.yaml` que o azd leu. | Verifique se você está na pasta do agente e se o nome do serviço corresponde; em seguida, atualize novamente. |
| As solicitações ainda vêm da versão com problema | O chamador está usando uma sessão fixada nessa versão. | Inicie uma nova sessão ou aguarde o tempo limite de inatividade. |
| `azd ai agent show` falha | Ele lê valores que `azd deploy` grava no ambiente azd, e ainda não há nenhum nesse ambiente. | Use `azd ai agent endpoint show`. Funciona em um ambiente recém-criado. |
| O pipeline não restaurou a versão | A falha ocorreu antes da promoção, então a produção nunca foi movida. | Não é necessário fazer nada. Verifique o endpoint para ter certeza. |

## Veja também

- [Lição 13: Envie agentes com CI/CD](README.md)
- [Gerenciar agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promover agentes hospedados para produção com a CLI do Desenvolvedor do Azure](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->