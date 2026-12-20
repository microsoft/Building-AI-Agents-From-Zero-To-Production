# Aula 12: Monitorar agentes em produção (rastreamento, KQL, avaliação contínua)

> **Status:** verificado em 10 de dezembro de 2026. O rastreamento no servidor está em disponibilidade geral; o rastreamento no cliente
> o rastreamento, a avaliação contínua e os Alertas de Avaliação estão em **(versão prévia)**. Etapas executadas
> em um projeto ativo do Microsoft Foundry estão listadas em **O que foi validado**.

[Aula 3](../lesson-3-agent-evals/README.md) ensinou você a avaliar um agente antes do lançamento e
apresentou a observabilidade. Esta aula trata do **pós-lançamento**: você descobre o que usuários reais
vivenciam, qual é a velocidade e o custo, e se a qualidade está caindo, sem precisar ler logs manualmente.

## O que você vai aprender

- Conectar um recurso do **Application Insights** baseado em workspace a um projeto do Foundry para que cada execução do agente gere rastreamentos.
- Adicionar o **rastreamento no cliente** (em versão prévia) para que seu próprio código e a execução do agente compartilhem um ID de rastreamento.
- Consultar a telemetria com **KQL**: execuções recentes, percentis de latência, taxa de erros, uso de tokens e custo.
- Anexar uma **regra de avaliação contínua** (em versão prévia) para que uma amostra de respostas reais seja pontuada automaticamente e, em seguida, consultar as pontuações.
- Saiba o que `azd ai agent monitor` fazem (somente agentes hospedados) e onde os alertas se encaixam.

## Pré-requisitos

- Aulas 1 a 3 concluídas; um projeto do Microsoft Foundry com uma `gpt-5.1` implantação; `az login` concluído.
- Python 3.12 ou posterior e `pip install -r requirements.txt` na raiz do repositório, além de
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Permissões para criar um recurso do Application Insights e um workspace do Log Analytics, **Leitor do Log Analytics**
  neles para executar consultas, e **Usuário do Foundry** para a identidade gerenciada do projeto (necessária para regras de avaliação).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` e preencher os espaços reservados.

## 1. Conectar o Application Insights ao projeto

Crie um workspace do Log Analytics e um recurso do Application Insights baseado em workspace e, em seguida, conecte-o:
no portal do Foundry, escolha **Operar > Administração** (ou **Criar > Agentes > Rastreamentos**) e **Conectar** um recurso do
Application Insights. Em seguida, os rastreamentos no servidor de agentes de prompt e hospedados fluem automaticamente;
nenhum código precisa ser adicionado.

O portal faz isso com um clique. Para criar um script, crie os recursos com `az`e, em seguida, adicione uma conexão do projeto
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
`APPINSIGHTS_RESOURCE_ID`. A criação do recurso do App Insights também cria um *Anomalias de falha* detector inteligente
regra de alerta no seu grupo de recursos; lembre-se dela em [Limpeza](#clean-up).

## 2. Criar o agente e emitir rastreamentos

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (rastreamento no cliente, **em versão prévia**) configura o exportador do Azure Monitor, faz três
perguntas usando o endpoint Responses do projeto e exibe um **ID de rastreamento**. As solicitações devem passar pelo
endpoint do projeto com um `agent_reference`, caso contrário, a avaliação contínua não poderá detectá-las.
Os prompts e as respostas **não** são registrados, a menos que você passe `--record-content`; use isso somente em desenvolvimento.
`--entra-auth` exporta usando sua identidade do Entra em vez da chave da cadeia de conexão (não verificado em execução real).

A telemetria leva alguns minutos para aparecer no Application Insights. Aguarde uma vez e, em seguida, faça a consulta. Logo após
conectar o Application Insights, o serviço pode levar vários minutos para começar a encaminhar os spans do servidor para ele:
na verificação em execução real, as três primeiras execuções iniciadas logo após a conexão produziram apenas spans do cliente, e
as execuções iniciadas mais tarde produziram ambos. Se os spans do servidor estiverem ausentes, envie mais perguntas após uma breve espera.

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

Os preços acima são espaços reservados; use os valores atuais da página de preços do Foundry.
Os spans do agente são registrados na `dependencies` tabela. Os campos usados pelas consultas, todos observados em uma execução real:

| Campo em `customDimensions` | Significado |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Qual agente e versão produziram o span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelo solicitado e modelo que respondeu (a resposta inclui um sufixo de data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens por chamada de modelo, em `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Associar um rastreamento a uma conversa ou resposta |

Duas coisas que surpreendem as pessoas:

- **Cada execução aparece duas vezes.** O serviço emite `invoke_agent <name>:<version>` e, com o rastreamento no cliente,
  seu processo emite `invoke_agent <name>`. O span do serviço tem `gen_ai.agent.version`; as consultas de execução, volume e
  erro mantêm apenas esse span para que cada execução seja contada uma vez.
- **Os nomes dos modelos incluem um sufixo de data** (por exemplo `gpt-5.1-2025-11-13`), então agrupe por modelo, não pelo nome da implantação.

Observado na execução real (3 perguntas): `chat` p50 de aproximadamente 1,7 s, serviço `invoke_agent` p50 de aproximadamente 2,5 s, e
266 tokens de entrada mais 505 de saída. A consulta de erros não retornou linhas porque nada falhou. As consultas de
falhas de chamadas de ferramentas (`execute_tool`) são escritas da mesma forma, mas **não foram verificadas em execução real**: o agente de demonstração não tem ferramentas.

## 4. Pontuar o tráfego real com avaliação contínua (em versão prévia)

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

A regra é acionada em `responseCompleted`, coleta uma amostra de uma porcentagem das respostas (`--sampling-rate`) e limita o custo com
`--max-hourly-runs` (o padrão do serviço é de 100 execuções por hora). Cada resposta amostrada se torna uma execução de
avaliação pontuada pelos avaliadores (padrão: relevância, adesão à tarefa, violência). Use uma taxa de amostragem baixa no
tráfego. Uma `scheduled` variante (`--interval-hours`, `--max-traces`) pontua rastreamentos recentes em intervalos; está em
**versão prévia** e **não foi verificada em execução real**.

Resultado em execução real: três respostas produziram três execuções concluídas. A solicitação fora do tópico que o agente
recusou corretamente recebeu 1,0 em relevância e não atingiu esse limite. Isso é um lembrete para analisar as falhas antes de
agir com base nelas: uma recusa pode ser o comportamento correto.

**Qual API?** O curso usa `openai_client.evals.create` mais `project_client.evaluation_rules.create_or_update`
porque é isso que a página do Learn sobre avaliação contínua documenta atualmente. O SDK do OpenAI exibe um
`DeprecationWarning` informando que a API Evals foi preterida, e o Learn não a menciona. Verifique a página novamente
antes de se basear nisso; esta aula não supõe qual é a substituição.

## 5. Acompanhar logs em tempo real com `azd ai agent monitor`

Para um **hospedado** agente (Aulas 4, 5 e 8) você pode transmitir logs do contêiner:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Isso não funciona para o agente de prompt desta aula. Os sinalizadores foram verificados com `azd ai agent monitor
--help` (azd agents 1.3.1) mas o comando **não foi verificado em execução real**.

## 6. Alertas e o painel (próximos passos)

Não verificado em execução real, exceto que a criação do Application Insights também cria uma regra de alerta de *Anomalias de falha* .
A guia **Criar > Agentes > Monitorar** do Foundry mostra avaliações recorrentes, red teaming agendado (em versão prévia)
e Alertas de Avaliação (em versão prévia). As regras de alerta do Azure Monitor baseadas em suas próprias consultas KQL (por exemplo, taxa de erros acima de
um limite) são a próxima etapa; crie-as com base nas consultas em `kql_queries.py`.

## O que foi validado

Validado em 10 de dezembro de 2026 com azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 e openai 3.63.0, em um projeto ativo:
criação dos recursos, conexão do projeto, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` e `errors` com o filtro final em `gen_ai.agent.version`, verificado
em comparação com uma contagem bruta de ambos os tipos de span; `trace`, `latency` e `tokens` em uma execução anterior),
`create_evaluation_rule.py` (avaliadores, continuous, list, results, pause, resume, delete) e limpeza.
A `errors` consulta não retornou linhas porque nada falhou, portanto o caminho de falha não foi exercitado em execução real.
**Não verificado em execução real:** a regra agendada, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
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

| Sintoma | Correção |
|---|---|
| As consultas não retornam linhas | Aguarde alguns minutos após a execução; confirme o intervalo de tempo e `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Máquina lenta; defina `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| As execuções de avaliação terminam com falha | Chame o agente pelo endpoint Responses do projeto com um `agent_reference`. |
| A regra de avaliação é negada | Conceda à identidade gerenciada do projeto a função **Usuário do Foundry** no recurso do Foundry. |
| A consulta é proibida | Adicione **Leitor do Log Analytics** (e Leitor de Dados de Monitoramento Privilegiado para tabelas protegidas). |
| HTTP 429 da API de consulta | O auxiliar aguarda e tenta novamente; reduza o intervalo. |
| As contagens parecem duplicadas | Você está contando spans do cliente e do serviço; filtre por `gen_ai.agent.version`. |

## Fontes

- [Configurar rastreamento para agentes do Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Rastreamento no cliente (em versão prévia)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Avaliação contínua e agendada (em versão prévia)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Painel de monitoramento de agentes](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Próximas etapas

- Use esses sinais para aprimorar o agente na [Aula 9](../../../lesson-9-agent-optimizer).
- Condicione lançamentos a avaliações e publique com segurança na [Aula 13](../../../lesson-13-agent-cicd).
- Agende execuções recorrentes ou orientadas por eventos com [Aula 10: rotinas](../lesson-10-routines/README.md) (em versão prévia).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->