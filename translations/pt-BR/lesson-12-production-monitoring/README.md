# Lição 12: Monitorar agentes em produção (rastreamento, KQL, avaliação contínua)

> **Status:** verificado em 10 de dezembro de 2026. O rastreamento do lado do servidor está disponível para o público geral; o rastreamento do lado do cliente
> o rastreamento, a avaliação contínua e os alertas de avaliação estão em **(versão prévia)**. As etapas executadas
> em um projeto ativo do Microsoft Foundry estão listadas em **O que foi validado**.

[A lição 3](../lesson-3-agent-evals/README.md) ensinou você a avaliar um agente antes do lançamento e
apresentou a observabilidade. Esta lição trata do **pós-lançamento**: você descobrirá o que os usuários reais
vivenciam, qual é a velocidade e o custo e se a qualidade está caindo, sem precisar ler logs manualmente.

## O que você vai aprender

- Conectar um recurso do **Application Insights** baseado em workspace a um projeto do Foundry para que cada execução do agente gere rastreamentos.
- Adicionar o **rastreamento do lado do cliente** (versão prévia) para que seu próprio código e a execução do agente compartilhem o mesmo ID de rastreamento.
- Consultar a telemetria com **KQL**: para ver execuções recentes, percentis de latência, taxa de erros, uso de tokens e custo.
- Anexar uma **regra de avaliação contínua** (versão prévia) para que uma amostra das respostas em produção seja pontuada automaticamente e, em seguida, consultar as pontuações.
- Saber o que `azd ai agent monitor` faz (somente agentes hospedados) e onde os alertas se encaixam.

## Pré-requisitos

- Lições 1 a 3 concluídas; um projeto do Microsoft Foundry com uma `gpt-5.1` implantação; `az login` concluído.
- Python 3.12+ e `pip install -r requirements.txt` na raiz do repositório, além de
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Permissões para criar um recurso do Application Insights e um workspace do Log Analytics, **Leitor do Log Analytics**
  neles para executar consultas e **Usuário do Foundry** para a identidade gerenciada do projeto (necessária para as regras de avaliação).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` e preencher os espaços reservados.

## 1. Conectar o Application Insights ao projeto

Crie um workspace do Log Analytics e um recurso do Application Insights baseado em workspace e, em seguida, conecte-o:
no portal do Foundry, escolha **Operar > Administrar** (ou **Criar > Agentes > Rastreamentos**) e **Conectar** um
recurso do Application Insights. Os rastreamentos do lado do servidor para agentes de prompt e hospedados passam a ser enviados automaticamente;
você não precisa adicionar código.

O portal faz isso com um clique. Para criar um script, crie os recursos com `az`e, em seguida, adicione uma conexão de projeto
da categoria `AppInsights` (a conexão é um recurso filho do projeto no ARM):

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

Coloque a cadeia de conexão em `.env` como `APPLICATIONINSIGHTS_CONNECTION_STRING` e o ID ARM do componente como
`APPINSIGHTS_RESOURCE_ID`. Criar o recurso do App Insights também cria uma regra de alerta *Anomalias de falha* do detector inteligente
no grupo de recursos; lembre-se dela em [Limpeza](#clean-up).

## 2. Criar o agente e emitir rastreamentos

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (o rastreamento do lado do cliente, **versão prévia**) configura o exportador do Azure Monitor, faz três
perguntas usando o endpoint Responses do projeto e imprime um **ID de rastreamento**. As solicitações devem passar pelo
endpoint do projeto com um `agent_reference`, caso contrário, a avaliação contínua não poderá detectá-las.
Os prompts e as respostas **não são** registrados, a menos que você passe `--record-content`; use isso somente durante o desenvolvimento.
`--entra-auth` exporta com sua identidade do Entra em vez da chave da cadeia de conexão (não verificado em produção).

A telemetria leva alguns minutos para aparecer no Application Insights. Aguarde uma vez e, em seguida, faça a consulta. Logo após
conectar o Application Insights, o serviço pode levar vários minutos para começar a encaminhar os spans do lado do servidor para ele:
na verificação em produção, as três primeiras execuções enviadas logo após a conexão produziram somente spans do lado do cliente, e
as execuções enviadas mais tarde produziram ambos. Se os spans do lado do servidor estiverem ausentes, envie mais perguntas após uma breve espera.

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

Os preços acima são valores de exemplo; use os valores atuais da página de preços do Foundry.
Os spans do agente são registrados na tabela `dependencies` . Os campos usados pelas consultas, todos observados em uma execução em produção:

| Campo em `customDimensions` | Significado |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Qual agente e versão produziram o span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelo solicitado e modelo que respondeu (a resposta inclui um sufixo de data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens por chamada de modelo, em spans de `chat` modelo |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Associar um rastreamento a uma conversa ou resposta |

Duas coisas que costumam surpreender:

- **Cada execução aparece duas vezes..** O serviço emite `invoke_agent <name>:<version>` e, com o rastreamento do lado do cliente,
  seu processo emite `invoke_agent <name>`. O span do serviço tem `gen_ai.agent.version`; as consultas de execução, volume e
  erro mantêm somente esse span para que cada execução seja contabilizada uma única vez.
- **Os nomes dos modelos incluem um sufixo de data** (por exemplo, `gpt-5.1-2025-11-13`), então agrupe por modelo, não por nome de implantação.

Observado na execução em produção (3 perguntas): `chat` p50 de cerca de 1,7 s, serviço `invoke_agent` p50 de cerca de 2,5 s e
266 tokens de entrada mais 505 de saída. A consulta de erros não retornou linhas porque nada falhou. As consultas de
falha de chamadas de ferramentas (`execute_tool`) são escritas da mesma forma, mas **não foram verificadas em produção**: o agente de demonstração não tem ferramentas.

## 4. Pontuar o tráfego em produção com avaliação contínua (versão prévia)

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

A regra é acionada em `responseCompleted`, amostra uma porcentagem das respostas (`--sampling-rate`) e limita o custo com
`--max-hourly-runs` (o padrão do serviço é 100 execuções por hora). Cada resposta amostrada se torna uma execução de avaliação
pontuada pelos avaliadores (padrão: relevância, cumprimento da tarefa e violência). Use uma taxa de amostragem baixa no
tráfego. Uma `scheduled` variante (`--interval-hours`, `--max-traces`) pontua rastreamentos recentes em intervalos regulares; ela está em
**versão prévia** e **não foi verificada em produção**.

Resultado em produção: três respostas geraram três execuções concluídas. A solicitação fora do tópico que o agente
recusou corretamente recebeu 1,0 em relevância e não atingiu esse limite. Isso serve como lembrete para analisar as falhas antes de
agir com base nelas: uma recusa pode ser a conduta correta.

**Qual API??** O curso usa `openai_client.evals.create` mais `project_client.evaluation_rules.create_or_update`
porque é isso que a página do Learn sobre avaliação contínua documenta atualmente. O SDK do OpenAI imprime um aviso
`DeprecationWarning` de que a API Evals está obsoleta, e o Learn não a menciona. Verifique a página novamente
antes de desenvolver com base nisso; esta lição não presume qual é a substituta.

## 5. Acompanhar logs em tempo real com `azd ai agent monitor`

Para um agente **hospedado** nas (lições 4, 5 e 8,) você pode transmitir os logs do contêiner:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Isso não funciona para o agente de prompt desta lição. Os sinalizadores foram verificados com `azd ai agent monitor
--help` (azd agents 1.3.1) mas o comando **não foi verificado em produção**.

## 6. Alertas e o painel (próximos passos)

Não verificado em produção, exceto pelo fato de que criar o Application Insights também cria uma regra de alerta de *Anomalias de falha* .
A guia **Criar > Agentes > Monitorar** do Foundry exibe avaliações recorrentes, red teaming agendado (versão prévia)
e alertas de avaliação (versão prévia). As regras de alerta do Azure Monitor baseadas em suas próprias consultas KQL (por exemplo, taxa de erros acima de
um limite) são a próxima etapa; crie-as com base nas consultas em `kql_queries.py`.

## O que foi validado

Validado em 10 de dezembro de 2026 com azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 e openai 3.63.0, em um projeto ativo:
criação dos recursos, da conexão do projeto, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` e `errors` com o filtro final em `gen_ai.agent.version`, verificado
em comparação com uma contagem bruta dos dois tipos de span; `trace`, `latency` e `tokens` em uma execução anterior),
`create_evaluation_rule.py` (avaliadores, contínuo, lista, resultados, pausar, retomar, excluir) e limpeza.
A consulta `errors` não retornou linhas porque nada falhou, portanto o caminho de falha não foi exercitado em produção.
**Não verificado em produção:** a regra agendada, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
as consultas de falha de chamadas de ferramentas, as regras de alerta e as exibições do portal. Os testes offline em
`tests/test_production_monitoring.py` não precisam de rede.

## Limpeza

Exclua nesta ordem. Primeiro, as regras agendadas, para interromper a cobrança:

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

## Solução de problemas

| Sintoma | Solução |
|---|---|
| As consultas não retornam linhas | Aguarde alguns minutos após a execução; confirme o intervalo de tempo e `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Máquina lenta; defina `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| As execuções de avaliação terminam com falha | Chame o agente pelo endpoint Responses do projeto com um `agent_reference`. |
| A regra de avaliação tem o acesso negado | Conceda à identidade gerenciada do projeto a função **Usuário do Foundry** no recurso do Foundry. |
| A consulta é proibida | Adicione as funções **Leitor do Log Analytics** (e Leitor de Dados de Monitoramento Privilegiado para tabelas protegidas). |
| HTTP 429 da API de consulta | O auxiliar aguarda e tenta novamente; reduza o intervalo. |
| As contagens parecem duplicadas | Você está contando spans do cliente e do serviço; filtre por `gen_ai.agent.version`. |

## Fontes

- [Configurar o rastreamento para agentes do Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Rastreamento do lado do cliente (versão prévia)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Avaliação contínua e agendada (versão prévia)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Painel de monitoramento de agentes](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Próximas etapas

- Use esses sinais para aprimorar o agente na [Lição 9](../../../lesson-9-agent-optimizer).
- Condicione as versões às avaliações e publique com segurança na [Lição 13](../../../lesson-13-agent-cicd).
- Agende execuções recorrentes ou acionadas por eventos com [Lição 10: rotinas](../lesson-10-routines/README.md) (versão prévia).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->