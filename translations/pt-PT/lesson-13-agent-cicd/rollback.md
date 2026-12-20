# Reverter um agente alojado

Uma versão de um agente alojado é imutável e os números de versão nunca são reutilizados. Por isso, uma reversão é uma **alteração de encaminhamento**: que aponta o ponto de acesso do agente para a última versão funcional. Nada é novamente compilado ou implementado, e a versão com problemas continua disponível para diagnóstico.

> **Estado:** verificado a 10 de dezembro de 2026 com azd 1.40.2 e a `azure.ai.agents` extensão 1.3.1. Partes das orientações do Learn para CI/CD estão marcadas como **(pré-visualização)**, por isso, os comandos e os resultados podem mudar. Este procedimento faz parte da [Lição 13](README.md).

## Antes de começar

Precisa de três coisas:

- O **nome do agente** (o `name` do serviço em `azure.yaml`) e o **nome do serviço** (a chave em `services:`). Na lição, são `dev-onboarding` para ambos. Os `azd ai agent` comandos recebem o nome do serviço. O azd termina com `no azure.ai.agent service named '<agent-name>' found in azure.yaml` quando lhe indica um nome de agente diferente do nome do serviço. Os URLs dos pedidos abaixo usam o nome do agente.
- O **número da última versão funcional**. O resumo do trabalho da execução com falhas apresenta-o como `Previous version`. Também pode consultá-lo no portal do Foundry.
- O ambiente azd para a fase que está a corrigir, criado com `azd env new` ou selecionado com `azd env select <environment>`, e credenciais autenticadas para o projeto.

## 1. Fixar o ponto de acesso na versão funcional

O ponto de acesso serve a versão mais recente, a menos que um seletor de versão indique o contrário. Adicione um seletor ao serviço em `azure.yaml`. Utilize um número de versão literal, uma única regra e 100% do tráfego. O azd não expande `${VAR}` as referências dentro deste bloco.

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

Aplique a alteração. Isto não cria uma nova versão:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

A etapa do pipeline **Repor a versão anterior** faz automaticamente o mesmo quando uma etapa posterior à promoção falha e apresenta um aviso. Essa etapa apenas restaura a versão anterior. Nunca elimina a versão candidata.

## 2. Verificar o que o ponto de acesso serve

Consulte novamente o seletor. O resultado tem de apresentar uma regra, para a versão funcional, com 100%:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Em seguida, confirme com um pedido real. Envie um **sem** uma sessão, porque uma sessão fixada numa versão permanece nessa versão enquanto o respetivo recurso de computação estiver em execução. A resposta indica a versão que respondeu em `agent_reference.version`:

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

Por fim, reproduza os casos de teste rápidos da mesma forma que o pipeline faz ([Passo 2 da lição](README.md#step-2-replay-the-smoke-cases)). Não especificam qualquer versão, por isso testam a rota que os seus clientes utilizam.

## 3. Perceber quem ainda está na versão com problemas

- **Os novos pedidos** seguem o ponto de acesso, pelo que chegam à versão funcional assim que a atualização for concluída.
- **As sessões fixadas numa versão** continuam a ser executadas nessa versão. Após o tempo limite de inatividade (15 minutos por predefinição) essa sessão retoma na versão do ponto de acesso.

## 4. Corrigir definitivamente

Voltar a fixar uma versão é uma solução temporária. Quando souber a causa, publique a correção através do pipeline:

1. Reverta ou corrija a alteração em `main`. Em seguida, o pipeline implementa uma versão **nova** , fixa a produção na versão que estiver ativa nesse momento, testa a versão candidata e promove-a após aprovação.
2. Não volte a executar o fluxo de trabalho de uma execução de um commit mais antigo. O primeiro passo é interrompido intencionalmente quando `main` existe um commit mais recente, para que uma execução desatualizada nunca possa substituir uma versão mais recente.
3. Registe o número da versão e o motivo no registo da versão (no pedido de alteração ou numa ocorrência). Uma fixação manual não fica guardada no git, porque o pipeline edita `azure.yaml` apenas na cópia do executor.

## Eliminar uma versão com problemas apenas como limpeza

Eliminar uma versão não é uma reversão, porque não altera o que o ponto de acesso serve. Quando o ponto de acesso estiver fixado em segurança e a versão já não for necessária, elimine apenas essa versão:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sem `--version`, o comando elimina todo o agente e todas as respetivas versões. `--force` termina as sessões ativas e é necessário como consentimento quando executa com `--no-prompt`.

## Quando a rota não muda

| Sintoma | Causa provável | O que fazer |
| --- | --- | --- |
| `endpoint update` pede-lhe que confirme uma alteração | O azd pede consentimento para uma alteração incompatível. `--force` ignora a confirmação. | Leia a mensagem e, em seguida, indique `--force` se a alteração for a que pretende. |
| `endpoint show` continua a apresentar a versão com problemas | A regra não foi guardada no `azure.yaml` que o azd leu. | Confirme que está na pasta do agente e que o nome do serviço corresponde e, em seguida, atualize novamente. |
| Os pedidos continuam a vir da versão com problemas | O autor do pedido está a utilizar uma sessão fixada nessa versão. | Inicie uma nova sessão ou aguarde que termine o tempo limite de inatividade. |
| `azd ai agent show` falha | Lê valores que `azd deploy` grava no ambiente azd, e este ambiente ainda não tem nenhum. | Utilize `azd ai agent endpoint show`. Funciona num ambiente novo. |
| O pipeline não restaurou a versão | A falha ocorreu antes da promoção, pelo que a produção nunca foi alterada. | Não é necessário fazer nada. Verifique o ponto de acesso para ter a certeza. |

## Veja também

- [Lição 13: Publicar agentes com CI/CD](README.md)
- [Gerir agentes alojados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promover agentes alojados para produção com o Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->