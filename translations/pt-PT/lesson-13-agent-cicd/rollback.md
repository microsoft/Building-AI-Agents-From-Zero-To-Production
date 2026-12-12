# Reverter um agente alojado

Um agente alojado é imutável e os números de versão nunca são reutilizados. Uma reversão é, por isso, uma **alteração de encaminhamento**: apontar o endpoint do agente para a última versão funcional. Nada é reconstruído nem implementado novamente, e a versão com problemas continua disponível para diagnóstico.

> **Estado:** verificado a 10 de dezembro de 2026 com azd 1.40.2 e a `azure.ai.agents` extensão 1.3.1. Partes das orientações do Learn para CI/CD de agentes alojados/estão assinaladas como **(pré-visualização)**, pelo que os comandos e os resultados podem mudar. Este procedimento faz parte da [Lição 13](README.md).

## Antes de começar

Precisa de três coisas:

- O **nome do agente** (o `name` do serviço em `azure.yaml`) e o **nome do serviço** (a chave em `services:`). Na lição, são `dev-onboarding` para ambos. Os `azd ai agent` comandos recebem o nome do serviço. azd termina com `no azure.ai.agent service named '<agent-name>' found in azure.yaml` quando lhe indica um nome de agente diferente do nome do serviço. Os URLs dos pedidos abaixo usam o nome do agente.
- O **número da última versão funcional**. O resumo do trabalho da execução com falhas apresenta-o como `Previous version`. Também o pode consultar no portal do Foundry.
- O ambiente azd do estágio que está a corrigir, criado com `azd env new` ou selecionado com `azd env select <environment>`, e credenciais autenticadas para o projeto.

## 1. Fixar o endpoint na versão funcional

O endpoint serve a versão mais recente, a menos que um seletor de versão indique o contrário. Adicione um seletor ao serviço em `azure.yaml`. Use um número de versão literal, uma única regra e 100 por cento do tráfego. azd não expande `${VAR}` referências dentro deste bloco.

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

Aplique-o. Isto não cria uma versão nova:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

O passo do pipeline **Repor a versão anterior** faz automaticamente o mesmo quando um passo após a promoção falha, e apresenta um aviso. Esse passo apenas restaura a versão anterior. Nunca elimina a versão candidata.

## 2. Verificar o que o endpoint serve

Volte a consultar o seletor. O resultado tem de apresentar uma regra, para a versão funcional, com 100 por cento:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Depois, confirme com um pedido real. Envie um **sem** uma sessão, porque uma sessão fixada numa versão permanece nessa versão enquanto o respetivo compute estiver em execução. A resposta indica a versão que respondeu em `agent_reference.version`:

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

Por fim, reproduza os casos de teste smoke da mesma forma que o pipeline ([Passo 2 da lição](README.md#step-2-replay-the-smoke-cases)). Não enviam nenhuma versão, pelo que testam a rota que os seus clientes utilizam.

## 3. Perceber quem ainda está na versão com problemas

- **Os novos pedidos** seguem o endpoint, pelo que chegam à versão funcional assim que a atualização for concluída.
- **As sessões fixadas numa versão** continuam a ser executadas nessa versão. Após o tempo limite de inatividade (15 minutos por predefinição) essa sessão é retomada na versão do endpoint.

## 4. Corrigir o problema definitivamente

Fixar novamente a versão é uma medida temporária. Quando souber a causa, publique a correção através do pipeline:

1. Reverta ou corrija a alteração em `main`. O pipeline implementa então uma versão **nova** e fixa a produção na versão que estiver ativa nesse momento, executa testes smoke à candidata e promove-a após aprovação.
2. Não volte a executar o workflow de uma execução de um commit mais antigo. O primeiro passo para deliberadamente quando `main` tem um commit mais recente, pelo que uma execução desatualizada nunca pode substituir uma versão mais recente.
3. Registe o número da versão e o motivo no registo de lançamento (no pull request ou numa issue). Uma fixação manual não é armazenada no git, porque o pipeline edita `azure.yaml` apenas na cópia do runner.

## Eliminar uma versão com problemas apenas como operação de limpeza

Eliminar uma versão não é uma reversão, porque isso não altera o que o endpoint serve. Quando o endpoint estiver fixado com segurança e a versão já não for necessária, elimine apenas essa versão:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sem `--version`, o comando elimina todo o agente e todas as respetivas versões. `--force` termina as sessões ativas e é necessário como consentimento quando executa com `--no-prompt`.

## Quando a rota não muda

| Sintoma | Causa provável | O que fazer |
| --- | --- | --- |
| `endpoint update` pede-lhe que confirme uma alteração | azd pede consentimento para uma alteração incompatível. `--force` ignora a confirmação. | Leia a mensagem e, em seguida, indique `--force` se a alteração for a que pretende. |
| `endpoint show` continua a apresentar a versão com problemas | A regra não foi guardada no `azure.yaml` que azd leu. | Confirme que está na pasta do agente e que o nome do serviço corresponde e, em seguida, atualize novamente. |
| Os pedidos continuam a vir da versão com problemas | O cliente está a utilizar uma sessão fixada nessa versão. | Inicie uma nova sessão ou aguarde até ao fim do tempo limite de inatividade. |
| `azd ai agent show` falha | Lê valores que `azd deploy` grava no ambiente azd, mas este ambiente ainda não tem nenhum. | Utilize `azd ai agent endpoint show`. Funciona num ambiente novo. |
| O pipeline não restaurou a versão | A falha ocorreu antes da promoção, pelo que a produção nunca foi alterada. | Não há nada a fazer. Confirme o endpoint para ter a certeza. |

## Ver também

- [Lição 13: Publicar agentes com CI/CD/CI/CD](README.md)
- [Gerir agentes alojados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promover agentes alojados para produção com o Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->