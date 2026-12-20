# Lição 12: Monitorizar agentes em produção (tracing, KQL, avaliação contínua)

> **Estado:** verificado a 10 de dezembro de 2026. O tracing do lado do servidor está geralmente disponível; o tracing do lado do cliente
> o tracing, a avaliação contínua e os Alertas de avaliação estão em **(pré-visualização)**. Passos executados
> num projeto Microsoft Foundry ativo estão listados em **O que foi validado**.

[A Lição 3](../lesson-3-agent-evals/README.md) ensinou-lhe a avaliar um agente antes do lançamento e
apresentou a observabilidade. Esta lição aborda o que acontece **após o lançamento**: fica a saber o que os utilizadores reais
experienciam, qual é a rapidez e o custo, e se a qualidade se degrada, sem ter de ler os registos manualmente.

## O que vai aprender

- Ligar um recurso de **Application Insights** baseado numa área de trabalho a um projeto Foundry, para que cada execução do agente produza traces.
- Adicionar **tracing do lado do cliente** (em pré-visualização) para que o seu próprio código e a execução do agente partilhem o mesmo ID de trace.
- Consultar a telemetria com **KQL**: execuções recentes, percentis de latência, taxa de erros, utilização de tokens e custos.
- Associar uma **regra de avaliação contínua** (em pré-visualização) para que uma amostra das respostas em produção seja avaliada automaticamente e, em seguida, consultar as pontuações.
- Saber o que `azd ai agent monitor` faz (apenas para agentes alojados) e onde se enquadram os alertas.

## Pré-requisitos

- Lições 1 a 3 concluídas; um projeto Microsoft Foundry com uma `gpt-5.1` implementação; `az login` concluído.
- Python 3.12 ou posterior e `pip install -r requirements.txt` na raiz do repositório, além de
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Permissões para criar um recurso Application Insights e uma área de trabalho do Log Analytics, **Leitor do Log Analytics**
  nesses recursos para executar consultas, e **Utilizador do Foundry** para a identidade gerida do projeto (necessária para as regras de avaliação).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` e preencher os marcadores de posição.

## 1. Ligar o Application Insights ao projeto

Crie uma área de trabalho do Log Analytics e um recurso Application Insights baseado numa área de trabalho e, em seguida, ligue-os:
no portal Foundry, selecione **Operar > Administrar** (ou **Criar > Agentes > Traces**) e **Ligar** um recurso
Application Insights. Os traces do lado do servidor para agentes de prompt e alojados são depois encaminhados automaticamente;
não é necessário adicionar código.

O portal faz isto com um só clique. Para o automatizar através de scripts, crie os recursos com `az`e, em seguida, adicione uma ligação ao projeto
com a categoria `AppInsights` (a ligação é um elemento subordinado do projeto no ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Coloque a cadeia de ligação em `.env` como `APPLICATIONINSIGHTS_CONNECTION_STRING` e o ID ARM do componente como
`APPINSIGHTS_RESOURCE_ID`. A criação do recurso App Insights também cria uma regra de alerta *Failure Anomalies* de deteção inteligente
no grupo de recursos; não se esqueça dela em [Limpar](#clean-up).

## 2. Criar o agente e emitir traces

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (o tracing do lado do cliente, **em pré-visualização,**) configura o exportador do Azure Monitor, coloca três
perguntas através do ponto final Responses do projeto e imprime um **ID de trace**. Os pedidos têm de passar pelo ponto final do
projeto com um `agent_reference`; caso contrário, a avaliação contínua não os consegue detetar.
Os prompts e as respostas **não são** registados, a menos que indique `--record-content`; utilize essa opção apenas durante o desenvolvimento.
`--entra-auth` exporta com a sua identidade Entra, em vez de utilizar a chave da cadeia de ligação (não verificado em execução real).

A telemetria demora alguns minutos a aparecer no Application Insights. Aguarde uma vez e, em seguida, execute a consulta. Imediatamente após
ligar o Application Insights, o serviço pode demorar vários minutos a começar a encaminhar os spans do lado do servidor para o recurso:
na verificação em produção, as três primeiras execuções enviadas logo após a ligação produziram apenas spans do lado do cliente, e
as execuções enviadas mais tarde produziram ambos os tipos. Se faltarem os spans do lado do servidor, envie mais perguntas após uma breve espera.

## 3. Consultar a telemetria com KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Os preços acima são marcadores de posição; utilize os valores atuais da página de preços do Foundry.
Os spans do agente são armazenados na tabela `dependencies` . Os campos utilizados pelas consultas, todos observados numa execução real:

| Campo em `customDimensions` | Significado |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Agente e versão que produziram o span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelo solicitado e modelo que respondeu (a resposta inclui um sufixo com a data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens por chamada do modelo, em spans de `chat` modelo |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Associar um trace a uma conversa ou resposta |

Há duas coisas que costumam surpreender:

- **Cada execução aparece duas vezes..** O serviço emite `invoke_agent <name>:<version>` e, com o tracing do lado do cliente,
  o seu processo emite `invoke_agent <name>`. O span do serviço tem `gen_ai.agent.version`; as consultas de execuções, volume e
  erros mantêm apenas esse span para que cada execução seja contabilizada uma única vez.
- **Os nomes dos modelos incluem um sufixo com a data** (por exemplo, `gpt-5.1-2025-11-13`), por isso agrupe por modelo e não por nome de implementação.

Observado na execução real: (3 perguntas): `chat` p50 de cerca de 1,7 s, serviço `invoke_agent` p50 de cerca de 2,5 s, e
266 tokens de entrada e 505 de saída. A consulta de erros não devolveu linhas porque não ocorreu nenhuma falha. As consultas de
falhas de chamadas a ferramentas (`execute_tool`) são escritas da mesma forma, mas **não foram verificadas em execução real**: o agente de demonstração não tem ferramentas.

## 4. Avaliar tráfego em produção com avaliação contínua (em pré-visualização)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

A regra é acionada em `responseCompleted`, amostra uma percentagem das respostas (`--sampling-rate`) e limita os custos com
`--max-hourly-runs` (o valor predefinido do serviço é de 100 execuções por hora). Cada resposta amostrada dá origem a uma execução de avaliação
avaliada pelos avaliadores (predefinidos: relevância, cumprimento da tarefa e violência). Utilize uma taxa de amostragem baixa no
tráfego. Uma `scheduled` variante (`--interval-hours`, `--max-traces`) avalia traces recentes com uma periodicidade definida; está em
**pré-visualização** e **não foi verificada em execução real**.

Resultado em produção: três respostas produziram três execuções concluídas. O pedido irrelevante que o agente recusou corretamente
obteve 1,0 em relevância e não atingiu esse limiar. É um lembrete para analisar as falhas antes de
agir com base nelas: uma recusa pode ser o comportamento correto.

**Qual API?** O curso utiliza `openai_client.evals.create` mais `project_client.evaluation_rules.create_or_update`
porque é isso que a página do Learn sobre avaliação contínua documenta atualmente. O SDK do OpenAI apresenta uma
`DeprecationWarning` mensagem a indicar que a API Evals está obsoleta, e o Learn não a menciona. Volte a consultar a página
antes de desenvolver com base nisto; esta lição não especula sobre uma substituição.

## 5. Acompanhar registos em produção com `azd ai agent monitor`

Para um agente **alojado** nas (Lições 4, 5 e 8) pode transmitir os registos do contentor:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Não funciona com o agente de prompt desta lição. Os sinalizadores foram verificados com `azd ai agent monitor
--help` (azd agents 1.3.1) mas o comando **não foi verificado em execução real**.

## 6. Alertas e o dashboard (o que fazer a seguir)

Não verificado em execução real, exceto pelo facto de a criação do Application Insights também criar uma regra de alerta *Failure Anomalies* .
O separador **Criar > Agentes > Monitorizar** do Foundry apresenta avaliações recorrentes, red teaming agendado (em pré-visualização)
e Alertas de avaliação (em pré-visualização). As regras de alerta do Azure Monitor com as suas próprias consultas KQL (por exemplo, uma taxa de erros superior a
um limiar) são o passo seguinte; crie-as a partir das consultas em `kql_queries.py`.

## O que foi validado

Validado a 10 de dezembro de 2026 com azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 e openai 3.63.0, num projeto ativo:
criação dos recursos, ligação ao projeto, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` e `errors` com o filtro final em `gen_ai.agent.version`, verificado
em relação à contagem não filtrada de ambos os tipos de span; `trace`, `latency` e `tokens` numa execução anterior),
`create_evaluation_rule.py` (avaliadores, contínua, listar, resultados, pausar, retomar, eliminar) e limpeza.
A consulta `errors` não devolveu linhas porque não ocorreu nenhuma falha, pelo que o respetivo percurso de falha não foi testado em produção.
**Não verificado em execução real:** a regra agendada, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
as consultas de falhas de chamadas a ferramentas, as regras de alerta e as vistas do portal. Os testes offline em
`tests/test_production_monitoring.py` não necessitam de rede.

## Limpar

Elimine os elementos pela seguinte ordem. Comece pelas regras agendadas para que deixem de gerar custos:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Resolução de problemas

| Sintoma | Solução |
|---|---|
| As consultas não devolvem linhas | Aguarde alguns minutos após a execução; confirme o intervalo de tempo e `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Máquina lenta; defina `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| As execuções de avaliação terminam com falha | Chame o agente através do ponto final Responses do projeto com um `agent_reference`. |
| A regra de avaliação é recusada | Atribua à identidade gerida do projeto a função **Utilizador do Foundry** no recurso Foundry. |
| A consulta é proibida | Adicione **Leitor do Log Analytics** (e Leitor de Dados de Monitorização Privilegiados para tabelas protegidas). |
| Erro HTTP 429 da API de consulta | O auxiliar aguarda e tenta novamente; reduza o intervalo. |
| As contagens parecem duplicadas | Está a contabilizar spans do cliente e do serviço; filtre por `gen_ai.agent.version`. |

## Fontes

- [Configurar o tracing para agentes Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracing do lado do cliente (em pré-visualização)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Avaliação contínua e agendada (em pré-visualização)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard de monitorização de agentes](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Passos seguintes

- Utilize estes sinais para melhorar o agente na [Lição 9](../../../lesson-9-agent-optimizer).
- Sujeite as versões a avaliações antes de as publicar e faça-o em segurança na [Lição 13](../../../lesson-13-agent-cicd).
- Agende execuções recorrentes ou acionadas por eventos com a [Lição 10: rotinas](../lesson-10-routines/README.md) (em pré-visualização).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->