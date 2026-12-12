# Lição 3: Avaliações de agentes com o Microsoft Foundry

Bem-vindo à terceira lição do curso **"Criar agentes de IA do zero à produção"** !!

Na [Lição 2](../lesson-2-agent-development/README.md) criou agentes. Nesta lição,
vai aprender a responder a uma pergunta muito mais difícil: **são assim tão bons?** Colocar um agente em produção que
funciona é fácil; saber se encaminha corretamente, se se mantém fundamentado nos seus dados e se utiliza as suas
ferramentas adequadamente é o que distingue uma demonstração de um sistema de produção.

Nesta lição, vamos abordar:

- Porque é que a avaliação de agentes é importante e em que difere dos testes tradicionais
- A diferença entre **observabilidade**, **testes de fumo**, e **avaliações**
- O fluxo de trabalho multiagente que vamos medir
- Os avaliadores integrados do **Microsoft Foundry** (relevância, fundamentação, precisão das chamadas de ferramentas e utilização dos resultados das ferramentas)
- Um guia passo a passo do pipeline de avaliação em [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Como o executar e interpretar os resultados

---

## Porque avaliar agentes?

Um teste unitário tradicional verifica que `add(2, 2) == 4`. Os agentes não funcionam assim — o mesmo
prompt pode gerar formulações diferentes em cada execução, as ferramentas podem ser chamadas por uma ordem diferente e
«correto» é muitas vezes uma questão de grau, não um valor booleano. Não é possível verificar correspondências exatas com cadeias de texto.

Em vez disso, avalia os agentes segundo **dimensões de qualidade** utilizando *avaliadores baseados em modelos* (também
designados por «LLM como juiz») além de verificações determinísticas da utilização das ferramentas. Isto permite saber, por exemplo:

- A resposta respondeu efetivamente à pergunta? (**relevância**)
- A resposta é sustentada pelos dados recuperados ou o agente alucinou? (**fundamentação**)
- O agente chamou a ferramenta correta com os argumentos certos? (**precisão das chamadas de ferramentas**)
- O agente utilizou efetivamente os dados devolvidos pela ferramenta? (**utilização dos resultados das ferramentas**)

### Três camadas complementares de qualidade

Estas técnicas não são concorrentes — um agente de produção utiliza as três:

| Camada | Pergunta a que responde | Custo | Quando é executada | Abordado em |
|-------|--------------------|------|--------------|------------|
| **Observabilidade / e rastreio** | *O que fez o agente, passo a passo?* | A ingestão e a retenção de telemetria podem ter custos | Continuamente em produção, após a configuração | Esta lição |
| **Testes de fumo** | *O agente está acessível e segue as instruções básicas do prompt??* | Uma ou mais chamadas a modelos em execução | Manualmente após a implementação neste curso | [Lição 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Avaliações** | *Quão **boas** são as respostas?* | Mais lentas, com custo por utilização do modelo | A pedido / noturnas / antes da disponibilização | Esta lição |

Os testes de fumo respondem a «avariou?»; as avaliações respondem a «é bom?». São necessários ambos.

---

## Pré-requisitos

1. Concluiu a [Lição 2](../lesson-2-agent-development/README.md) (agentes + armazenamento vetorial).
2. Um projeto do **Microsoft Foundry** com a função **Foundry User** e uma implementação de chat para o juiz. Consulte os [pré-requisitos da avaliação na cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autenticada: `az login`.
4. **Python 3.12+** e o ambiente virtual da Lição 2 ativado. Na raiz do repositório:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Reutilize as variáveis de ambiente da raiz do repositório `.env`:

   | Variável | Finalidade |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | O ponto de terminação do projeto Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Lido pelos agentes através de `FoundryChatClient` **e pelo** auxiliar de avaliação. |
   | `FOUNDRY_MODEL` | Implementação do modelo em que os **agentes** são executados (por exemplo, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementação para pedidos de programação (tem como predefinição `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | O armazenamento vetorial do diretório de funcionários criado na Lição 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implementação do modelo utilizada **pelos avaliadores** (tem como predefinição `FOUNDRY_MODEL`, e depois `gpt-5.1`) |

> Os próprios avaliadores são suportados por um modelo, pelo que `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> determina qual a implementação que faz a avaliação — não tem de ser o mesmo modelo que os seus
> agentes utilizam.

---

## O fluxo de trabalho que vamos avaliar

Para avaliar algo, primeiro é necessário executá-lo. Nesta lição, vamos reutilizar o fluxo de trabalho **de integração de programadores**
multiagente: um coordenador de **triagem** encaminha o pedido para um de três especialistas.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

O fluxo de trabalho é criado com a orquestração **handoff** do Microsoft Agent Framework. A
ideia fundamental para a avaliação é que **cada turno do agente é persistido no servidor** e identificado por um
`response_id`. São esses IDs que fornecemos ao serviço de avaliação.

---

## O pipeline de avaliação, passo a passo

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementa um pipeline de seis passos. Eis o que cada passo faz
e porquê.

### Passo 1 — Executar o fluxo de trabalho e registar os IDs das respostas

O exemplo passa `store=True` nas opções predefinidas de cada agente e executa `workflow.run(query, stream=True)`. Para cada agente, regista cada `AgentResponseUpdate.response_id`distinto. Um ID de resposta identifica uma resposta de modelo armazenada, não uma conversa inteira. As respostas persistidas são o
material para avaliação — está a avaliar respostas *reais* com formato de produção, e não respostas
geradas novamente.

### Passo 2 — Resumir o que foi capturado

É apresentado um breve resumo do número de respostas produzidas por cada agente, para que possa confirmar que o fluxo de trabalho
testou efetivamente os agentes que pretende avaliar.

### Passo 3 — Obter as respostas finais

Para cada agente, a última `response_id` é obtida através do cliente
compatível com OpenAI do projeto (`project_client.get_openai_client().responses.retrieve(...)`) para que possa pré-visualizar o
texto que será avaliado.

### Passo 4 — Criar a avaliação

É criada uma avaliação com quatro avaliadores integrados do Foundry: **avaliadores integrados do Foundry**:

| Avaliador | `evaluator_name` | O que mede |
|-----------|------------------|------------------|
| Relevância | `builtin.relevance` | A resposta satisfaz o pedido do utilizador? |
| Fundamentação | `builtin.groundedness` | A resposta é sustentada pelos dados das/ferramentas (recuperados ou foi alucinada?)? |
| Precisão das chamadas de ferramentas | `builtin.tool_call_accuracy` | Foram chamadas as ferramentas certas com os argumentos corretos? |
| Utilização dos resultados das ferramentas | `builtin.tool_output_utilization` | O agente utilizou efetivamente os resultados das ferramentas na resposta? |

Cada avaliador é inicializado com a implementação indicada por `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Porque estes quatro??** A relevância e a fundamentação medem a *qualidade da resposta*; Os dois avaliadores de ferramentas
> medem o *comportamento agêntico* — a parte que as métricas tradicionais de PLN não conseguem captar de todo. Num sistema
> multiagente que utiliza ferramentas, é muitas vezes nas métricas das ferramentas que se escondem as regressões mais importantes.

### Passo 5 — Executar a avaliação

Os `response_id`s capturados são passados a `evals.runs.create(...)` como origem dos dados. O
serviço volta a processar cada resposta armazenada com todos os avaliadores.

### Passo 6 — Monitorizar e interpretar os resultados

Quando a execução termina, o exemplo apresenta a contagem de resultados e um
**`report_url`** — uma ligação direta para o portal Foundry, onde pode consultar as pontuações de cada métrica,
de aprovações/e falhas, bem como as respostas avaliadas individualmente. Uma execução falhada ou cancelada gera um erro. O exemplo deixa de consultar o estado após 15 minutos; isto não **a** execução na cloud. Utilize o ID apresentado para a consultar no portal.

---

## Executar

```bash
python lesson-3-agent-evals/agent-evals.py
```

Por predefinição, avalia a primeira consulta de exemplo
(`"I'm new here! Has anyone worked at Microsoft here?"`). Estão incluídas mais duas consultas de exemplo, para aprendizagem e programação;
estão incluídas em `run_evaluation_workflow()` — altere a variável `query` para experimentar cenários de encaminhamento
que testem mais agentes numa única execução.

Fluxo esperado na consola:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observabilidade e rastreio

As avaliações dizem-lhe *quão boas* foram as respostas; a **observabilidade** diz-lhe *o que aconteceu*
para as produzir. O script de avaliação utiliza IDs de respostas armazenadas e não ativa o rastreio nem necessita de um recurso do Application Insights. Para o ativar, ligue o Application Insights ao projeto, instale o exportador opcional no ambiente virtual e ative-o uma vez em `create_agents`, logo após construir `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Utilize o rastreio para investigar uma pontuação baixa: por exemplo, o agente de funcionários chegou a chamar a pesquisa de ficheiros? Mantenha desativada a gravação de conteúdos sensíveis quando utilizar dados reais de funcionários. A ingestão e a retenção de telemetria podem ter custos.

---

## De «executa» a «é bom»: como utilizar isto na prática

- **Critério de disponibilização.** Execute avaliações com um conjunto fixo de consultas representativas antes de
  promover um novo prompt ou modelo. Compare as pontuações com as da versão anterior — considere uma descida uma
  regressão.
- **Indicador de qualidade noturno.** Agende a avaliação para detetar desvios causados por alterações nos dados ou nas
  dependências.
- **Combine com testes de fumo.** Execute o teste de fumo da [Lição 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  num ponto de terminação implementado. Utilize avaliações agendadas ou antes de uma disponibilização para uma verificação de qualidade mais aprofundada; neste curso, nenhuma destas verificações em execução é executada automaticamente a cada integração de alterações.

---

## Nota sobre a compatibilidade do SDK

O exemplo utiliza o cliente OpenAI associado ao projeto e o [contrato de avaliação das respostas armazenadas](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Ao seguir o guia, mantenha as dependências fixadas do curso. Se uma métrica específica das ferramentas não tiver pontuação, verifique se a resposta continha efetivamente uma chamada a uma ferramenta ou o respetivo resultado; uma resposta que contenha apenas um handoff não é uma resposta completa.

A biblioteca cliente OpenAI pode emitir um aviso de descontinuação relativo à API Evals da OpenAI. Este exemplo chama **o ponto de terminação do seu projeto Foundry,**, não `api.openai.com`; consulte o guia do Microsoft Foundry acima para conhecer o contrato do serviço Azure.

---

## O que fazer a seguir

A avaliação não termina quando o sistema é lançado. [A Lição 12](../lesson-12-production-monitoring/README.md) avalia o tráfego em produção de forma contínua, a [Lição 9](../lesson-9-agent-optimizer/README.md) utiliza um conjunto de dados de avaliação para melhorar automaticamente um agente na versão de (pré-visualização), e a [Lição 13](../lesson-13-agent-cicd/README.md) transforma as avaliações e os testes de fumo em critérios para os pedidos de integração de alterações.

---

## Recursos

- [Avaliar modelos e aplicações de IA generativa (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Avaliadores integrados para IA generativa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilidade no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orquestração de handoff de agentes](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Descrição geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizar o Microsoft Copilot harness com agentes de prompt (pré-visualização)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do Microsoft Copilot harness e resiliência de agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes suportados pelo Microsoft Copilot harness no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e agentes de motor personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Descrição geral do rastreio de agentes e considerações sobre custos](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->