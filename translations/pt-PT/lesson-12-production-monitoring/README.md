# Lição 12: Monitorizar agentes em produção (tracing, KQL, avaliação contínua)

> **Estado:** verificado em 10 de dezembro de 2026. O tracing do lado do servidor está geralmente disponível; o tracing do lado do cliente
> o tracing, a avaliação contínua e os alertas de avaliação estão em **(pré-visualização)**. Os passos executados
> num projeto Microsoft Foundry ativo estão indicados em **O que foi validado**.

[Lição 3](../lesson-3-agent-evals/README.md) ensinou-lhe a avaliar um agente antes do lançamento e
apresentou a observabilidade. Esta lição aborda o que acontece **após o lançamento**: descobre sobre a experiência dos utilizadores reais
a rapidez, o custo e se a qualidade se deteriora, sem ter de ler os registos manualmente.

## O que vai aprender

- Ligar um recurso **Application Insights** baseado numa área de trabalho a um projeto Foundry, para que cada execução do agente produza traces.
- Adicionar **tracing do lado do cliente** (em pré-visualização) para que o seu código e a execução do agente partilhem o mesmo ID de trace.
- Consultar a telemetria com **KQL**: para ver execuções recentes, percentis de latência, taxa de erros, utilização de tokens e custos.
- Associar uma **regra de avaliação contínua** (em pré-visualização) para que uma amostra de respostas em produção seja pontuada automaticamente e, em seguida, consultar as pontuações.
- Saber o que `azd ai agent monitor` faz (apenas agentes alojados) e onde se enquadram os alertas.

## Pré-requisitos

- Lições 1 a 3 concluídas; um projeto Microsoft Foundry com uma `gpt-5.1` implementação; `az login` concluídos.
- Python 3.12+ e `pip install -r requirements.txt` na raiz do repositório, além de
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Permissões para criar um recurso Application Insights e uma área de trabalho do Log Analytics, **Log Analytics Reader**
  nesses recursos para executar consultas, e **Foundry User** para a identidade gerida do projeto (necessário para as regras de avaliação).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` e preencher os marcadores de posição.

## 1. Ligar o Application Insights ao projeto

Crie uma área de trabalho do Log Analytics e um recurso Application Insights baseado numa área de trabalho e, em seguida, ligue-o:
no portal Foundry, selecione **Operar > Administração** (ou **Criar > Agentes > Traces**) e **Ligar** um recurso
Application Insights. Em seguida, os traces do lado do servidor para agentes de prompt e alojados são encaminhados automaticamente;
não tem de adicionar código.

O portal faz isto com um clique. Para criar o script, crie os recursos com `az`e, em seguida, adicione uma ligação ao projeto
da categoria `AppInsights` (a ligação é um elemento subordinado do projeto no ARM):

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
no grupo de recursos; não se esqueça dela em [Limpeza](#clean-up).

## 2. Criar o agente e emitir traces

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (o tracing do lado do cliente, **em pré-visualização,**) configura o exportador do Azure Monitor, faz três
perguntas através do ponto final Responses do projeto e apresenta um **ID de trace**. Os pedidos têm de passar pelo
ponto final do projeto com um `agent_reference`; caso contrário, a avaliação contínua não os consegue detetar.
Os prompts e as respostas **não** são registados, a menos que transmita `--record-content`; utilize-o apenas durante o desenvolvimento.
`--entra-auth` exporta com a sua identidade Entra em vez da chave da cadeia de ligação (não verificado em produção).

A telemetria demora alguns minutos a aparecer no Application Insights. Aguarde uma vez e, em seguida, execute a consulta. Logo após
ligar o Application Insights, o serviço pode demorar vários minutos a começar a encaminhar spans do lado do servidor para o recurso:
na verificação em produção, as três primeiras execuções, enviadas imediatamente após a ligação, produziram apenas spans do lado do cliente, e
as execuções enviadas mais tarde produziram ambos os tipos. Se os spans do lado do servidor não aparecerem, envie mais perguntas após uma breve espera.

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
Os spans do agente são armazenados na tabela `dependencies` . Os campos utilizados pelas consultas, todos observados numa execução em produção:

| Campo em `customDimensions` | Significado |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Que agente e versão produziram o span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelo solicitado e modelo que respondeu (a resposta inclui um sufixo de data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens por chamada de modelo, em `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Associar um trace a uma conversa ou resposta |

Há dois aspetos que costumam surpreender:

- **Cada execução aparece duas vezes.** O serviço emite `invoke_agent <name>:<version>` e, com o tracing do lado do cliente,
  o seu processo emite `invoke_agent <name>`. O span do serviço tem `gen_ai.agent.version`; as consultas de execuções, volume e
  erros mantêm apenas esse span, para contar cada execução uma só vez.
- **Os nomes dos modelos incluem um sufixo de data** (por exemplo, `gpt-5.1-2025-11-13`), por isso agrupe por modelo, não pelo nome da implementação.

Observado na execução em produção (3 perguntas): `chat` p50 de cerca de 1,7 s, serviço `invoke_agent` p50 de cerca de 2,5 s e
266 tokens de entrada mais 505 de saída. A consulta de erros não devolveu linhas porque não ocorreu nenhuma falha. As consultas de falhas de chamadas de ferramentas
de falhas de chamadas de ferramentas (`execute_tool`) são escritas da mesma forma, mas **não foram verificadas em produção**: , pois o agente de demonstração não tem ferramentas.

## 4. Pontuar o tráfego em produção com avaliação contínua (em pré-visualização)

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

A regra é acionada em `responseCompleted`, recolhe uma amostra de uma percentagem das respostas (`--sampling-rate`) e limita os custos com
`--max-hourly-runs` (a predefinição do serviço é de 100 execuções por hora). Cada resposta selecionada torna-se uma execução de avaliação
pontuada pelos avaliadores (predefinição: relevância, cumprimento da tarefa, violência). Utilize uma taxa de amostragem baixa no tráfego
real. Uma `scheduled` variante (`--interval-hours`, `--max-traces`) pontua traces recentes numa periodicidade definida; está em
**pré-visualização** e **não foi verificada em produção**.

Resultado em produção: três respostas produziram três execuções concluídas. O pedido fora de contexto, que o agente
recusou corretamente, obteve 1,0 em relevância e não atingiu esse limiar. Isto é um lembrete para analisar as falhas antes de
agir com base nelas: uma recusa pode ser a resposta correta.

**Que API?** O curso utiliza `openai_client.evals.create` mais `project_client.evaluation_rules.create_or_update`
porque é isso que a página do Learn sobre avaliação contínua documenta atualmente. O SDK OpenAI apresenta um aviso
`DeprecationWarning` de que a Evals API está obsoleta, e o Learn não a menciona. Volte a consultar a página
antes de desenvolver com base nisto; esta lição não tenta adivinhar uma substituição.

## 5. Monitorizar registos em produção com `azd ai agent monitor`

Para um agente **alojado** nas (Lições 4, 5 e 8,) pode transmitir os registos do contentor:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Não funciona com o agente de prompt desta lição. Os sinalizadores foram verificados com `azd ai agent monitor
--help` (azd agents 1.3.1) mas o comando **não foi verificado em produção**.

## 6. Alertas e o dashboard (próximos passos)

Não verificado em produção, exceto pelo facto de a criação do Application Insights também criar uma regra de alerta *Failure Anomalies* .
O separador **Criar > Agentes > Monitorizar** do Foundry apresenta avaliações recorrentes, red teaming agendado (em pré-visualização)
e alertas de avaliação (em pré-visualização). As regras de alerta do Azure Monitor com as suas próprias consultas KQL, (por exemplo, uma taxa de erros acima de
um limiar,) são o passo seguinte; crie-as a partir das consultas em `kql_queries.py`.

## O que foi validado

Validado em 10 de dezembro de 2026 com azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 e openai 3.63.0, num projeto ativo:
criação dos recursos, ligação ao projeto, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` e `errors` com o filtro final em `gen_ai.agent.version`, verificado
em comparação com uma contagem bruta de ambos os tipos de span; `trace`, `latency` e `tokens` numa execução anterior),
`create_evaluation_rule.py` (avaliadores, contínua, list, results, pause, resume, delete) e limpeza.
A `errors` consulta não devolveu linhas porque não ocorreu nenhuma falha, pelo que o respetivo percurso de falha não foi testado em produção.
**Não verificado em produção:** a regra agendada, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
as consultas de falhas de chamadas de ferramentas, as regras de alerta e as vistas do portal. Os testes offline em
`tests/test_production_monitoring.py` não requerem rede.

## Limpeza

Elimine pela ordem indicada. Primeiro, as regras agendadas, para que deixem de gerar custos:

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
| A regra de avaliação é rejeitada | Atribua à identidade gerida do projeto a função **Foundry User** no recurso Foundry. |
| A consulta é proibida | Adicione **Log Analytics Reader** (e Privileged Monitoring Data Reader para tabelas protegidas). |
| HTTP 429 da API de consulta | O auxiliar aguarda e volta a tentar; reduza o intervalo. |
| As contagens parecem duplicadas | Está a contar spans do cliente e do serviço; filtre por `gen_ai.agent.version`. |

## Fontes

- [Configurar tracing para agentes Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracing do lado do cliente (em pré-visualização)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Avaliação contínua e agendada (em pré-visualização)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard de monitorização de agentes](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Próximos passos

- Utilize estes sinais para melhorar o agente na [Lição 9](../../../lesson-9-agent-optimizer).
- Imponha critérios de avaliação às versões e publique-as em segurança na [Lição 13](../../../lesson-13-agent-cicd).
- Agende execuções recorrentes ou acionadas por eventos com [Lição 10: rotinas](../lesson-10-routines/README.md) (em pré-visualização).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->