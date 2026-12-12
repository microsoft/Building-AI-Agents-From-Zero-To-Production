# Lição 3: Avaliações de agentes com o Microsoft Foundry

Boas-vindas à terceira lição do curso **"Construindo agentes de IA do zero à produção"** !!

Na [Lição 2](../lesson-2-agent-development/README.md) você criou agentes. Nesta lição, você
vai aprender a responder a uma pergunta muito mais difícil: **eles são bons mesmo?** ? Colocar no ar um agente que
funciona é fácil; saber se ele encaminha corretamente, se mantém as respostas fundamentadas nos seus dados e se usa as
ferramentas adequadamente é o que diferencia uma demonstração de um sistema de produção.

Nesta lição, vamos abordar:

- Por que a avaliação de agentes é importante e como ela difere dos testes tradicionais
- A diferença entre **observabilidade**, **testes básicos**, e **avaliações**
- O fluxo de trabalho multiagente que vamos medir
- Os avaliadores integrados do **Microsoft Foundry** (relevância, fundamentação, precisão das chamadas de ferramentas e utilização dos resultados das ferramentas)
- Um passo a passo do pipeline de avaliação no [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Como executá-lo e interpretar os resultados

---

## Por que avaliar agentes?

Um teste de unidade tradicional verifica se `add(2, 2) == 4`. Agentes não funcionam assim — o mesmo
prompt pode gerar textos diferentes a cada execução, as ferramentas podem ser chamadas em ordens diferentes e
“correto” costuma ser uma questão de grau, não uma resposta booleana. Não é possível verificar correspondências exatas de strings.

Em vez disso, você avalia os agentes segundo **dimensões de qualidade** usando *avaliadores* (baseados em modelos
também) chamados de “LLM como juiz”, além de verificações determinísticas do uso de ferramentas. Isso permite saber, por exemplo:

- A resposta realmente abordou a pergunta? (**relevância**)
- A resposta é respaldada pelos dados recuperados ou o agente alucinou? (**fundamentação**)
- O agente chamou a ferramenta correta com os argumentos corretos? (**precisão das chamadas de ferramentas**)
- O agente realmente usou o que a ferramenta retornou? (**utilização dos resultados das ferramentas**)

### Três camadas complementares de qualidade

Estas técnicas não competem entre si — um agente de produção usa as três:

| Camada | Pergunta respondida | Custo | Quando é executada | Abordado em |
|-------|--------------------|------|--------------|------------|
| **Observabilidade / e rastreamento** | *O que o agente fez, passo a passo?* | A ingestão e a retenção de telemetria podem gerar cobranças | Continuamente em produção, após a configuração | Esta lição |
| **Testes básicos** | *O agente está acessível e segue o prompt básico??* | Uma ou mais chamadas ao modelo em execução | Manualmente após a implantação neste curso | [Lição 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Avaliações** | *Quão **boas** são as respostas?* | Mais lentas; cobradas conforme o uso do modelo | Sob demanda / todas as noites / antes do lançamento | Esta lição |

Os testes básicos respondem “algo parou de funcionar?”; as avaliações respondem “está bom?”. Você precisa dos dois.

---

## Pré-requisitos

1. Concluiu a [Lição 2](../lesson-2-agent-development/README.md) (agentes + armazenamento vetorial).
2. Um projeto do **Microsoft Foundry** com a função **Foundry User** e uma implantação de chat para o avaliador. Confira os [pré-requisitos de avaliação na nuvem](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autenticada: `az login`.
4. **Python 3.12+** e o ambiente virtual da Lição 2 ativado. Na raiz do repositório:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Reutilize as variáveis de ambiente da raiz do repositório `.env`:

   | Variável | Finalidade |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint do seu projeto do Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Lido pelos agentes em `FoundryChatClient` **e pelo** auxiliar de avaliação. |
   | `FOUNDRY_MODEL` | Implantação do modelo em que os **agentes** são executados (por exemplo, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implantação para solicitações de programação (usa como padrão `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Armazenamento vetorial de diretório de funcionários criado na Lição 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implantação do modelo usada **pelos avaliadores** (usa como padrão `FOUNDRY_MODEL`, depois `gpt-5.1`) |

> Os avaliadores também são alimentados por um modelo, então `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> controla qual implantação fará a avaliação — não precisa ser o mesmo modelo usado pelos
> agentes.

---

## O fluxo de trabalho que estamos avaliando

Para avaliar algo, primeiro é preciso executá-lo. Nesta lição, reutilizamos o fluxo de trabalho multiagente **Developer Onboarding**
: um **coordenador de triagem** encaminha solicitações a três especialistas.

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

O fluxo de trabalho é criado com a orquestração de **transferência** do Microsoft Agent Framework. O ponto
principal para a avaliação é que **cada turno do agente é persistido no servidor** e identificado por um
`response_id`. Esses IDs são o que fornecemos ao serviço de avaliação.

---

## O pipeline de avaliação, passo a passo

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementa um pipeline de seis etapas. Veja o que cada etapa faz
e por quê.

### Etapa 1 — Execute o fluxo de trabalho e acompanhe os IDs de resposta

O exemplo passa `store=True` em cada opção padrão do agente e executa `workflow.run(query, stream=True)`. Para cada agente, ele registra cada `AgentResponseUpdate.response_id`ID de resposta distinto. Um ID de resposta identifica uma resposta armazenada do modelo, não uma conversa inteira. As respostas persistidas são a matéria-prima
da avaliação — você está classificando respostas *reais* com formato semelhante ao da produção, não respostas
geradas novamente.

### Etapa 2 — Faça um resumo do que foi capturado

Um resumo rápido mostra quantas respostas cada agente produziu, para que você confirme se o fluxo de trabalho
realmente exercitou os agentes que pretende avaliar.

### Etapa 3 — Obtenha as respostas finais

A última resposta de cada agente `response_id` é recuperada por meio do
cliente (`project_client.get_openai_client().responses.retrieve(...)`) compatível com OpenAI do projeto, para que você possa visualizar o
texto que será avaliado.

### Etapa 4 — Crie a avaliação

Uma avaliação é criada com quatro avaliadores integrados do Foundry: **avaliadores**:

| Avaliador | `evaluator_name` | O que mede |
|-----------|------------------|------------------|
| Relevância | `builtin.relevance` | A resposta atende à solicitação do usuário? |
| Fundamentação | `builtin.groundedness` | A resposta é respaldada pelos dados recuperados da/ferramenta (ou foi alucinada?)? |
| Precisão das chamadas de ferramentas | `builtin.tool_call_accuracy` | As ferramentas corretas foram chamadas com os argumentos corretos? |
| Utilização dos resultados das ferramentas | `builtin.tool_output_utilization` | O agente realmente usou os resultados das ferramentas na resposta? |

Cada avaliador é inicializado com a implantação especificada por `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Por que esses quatro??** Relevância e fundamentação medem a *qualidade da resposta*; os dois avaliadores de ferramentas medem o
> comportamento *agêntico* — a parte que as métricas tradicionais de PLN não capturam. Em um sistema
> multiagente que usa ferramentas, é comum que as métricas de ferramentas revelem regressões importantes.

### Etapa 5 — Execute a avaliação

As respostas capturadas `response_id`são fornecidas ao `evals.runs.create(...)` como fonte de dados. O
serviço reproduz cada resposta armazenada em todos os avaliadores.

### Etapa 6 — Monitore e leia os resultados

Quando a execução terminar, o exemplo exibirá a contagem de resultados e um
**`report_url`** link direto para o portal do Foundry, onde você pode inspecionar as pontuações por métrica,
aprovações/e reprovações, além das respostas avaliadas individualmente. Uma execução com falha ou cancelada gera um erro. O exemplo para de consultar o status após 15 minutos; isso **não** cancela a execução na nuvem. Use o ID exibido para consultá-la no portal.

---

## Execute

```bash
python lesson-3-agent-evals/agent-evals.py
```

Por padrão, o exemplo avalia a primeira consulta
(`"I'm new here! Has anyone worked at Microsoft here?"`). Há mais duas consultas de exemplo, para aprendizagem e programação,
incluídas em `run_evaluation_workflow()` — troque a `query` variável para experimentar cenários de encaminhamento
que exercitem mais agentes em uma única execução.

Fluxo esperado no console:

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

## Observabilidade e rastreamento

As avaliações indicam *quão boas* foram as respostas; a **observabilidade** indica *o que aconteceu*
para produzi-las. O script de avaliação usa IDs de respostas armazenadas, não ativa o rastreamento nem exige um recurso do Application Insights. Para habilitá-lo, conecte o Application Insights ao projeto, instale o exportador opcional no ambiente virtual e ative-o uma vez em `create_agents`, logo após criar `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Use o rastreamento para investigar uma pontuação baixa: por exemplo, o agente de funcionários chegou a chamar a pesquisa de arquivos? Não grave conteúdo sensível quando trabalhar com dados reais de funcionários. A ingestão e a retenção de telemetria podem gerar cobranças.

---

## De “executa” a “é bom”: como usar isso na prática

- **Critério antes do lançamento.** Execute avaliações com um conjunto fixo de consultas representativas antes de
  promover um novo prompt ou modelo. Compare as pontuações com a versão anterior — trate uma queda como
  regressão.
- **Indicador noturno de qualidade.** Agende a avaliação para detectar desvios causados por alterações nos dados ou nas
  dependências.
- **Combine com testes básicos.** Execute o [teste básico da Lição 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  em um endpoint implantado. Use avaliações programadas ou antes do lançamento para uma verificação de qualidade mais aprofundada; neste curso, nenhuma das verificações em tempo real é executada automaticamente a cada merge.

---

## Observação sobre compatibilidade do SDK

O exemplo usa o cliente OpenAI com escopo do projeto e o contrato de avaliação de [respostas armazenadas](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Ao seguir o passo a passo, mantenha as dependências fixadas do curso. Se uma métrica específica de ferramenta não tiver pontuação, confira se a resposta realmente incluiu uma chamada à ferramenta ou o resultado dela; uma resposta que contém apenas uma transferência não é uma resposta completa.

A biblioteca cliente da OpenAI pode emitir um aviso de descontinuação sobre a API Evals da OpenAI. Este exemplo chama o endpoint do seu projeto do Foundry, **não**, a API Evals; use o guia do Microsoft Foundry acima para conhecer o contrato do serviço do Azure. `api.openai.com`Para onde ir em seguida

---

## A avaliação não termina no lançamento.

A [Lição 12](../lesson-12-production-monitoring/README.md) avalia o tráfego em produção com avaliação contínua, a [Lição 9](../lesson-9-agent-optimizer/README.md) usa um conjunto de dados de avaliação para aprimorar automaticamente um agente em (versão prévia), e a [Lição 13](../lesson-13-agent-cicd/README.md) transforma avaliações e testes básicos em critérios de aprovação de pull requests.

---

## Recursos

- [Avaliar modelos e aplicativos de IA generativa (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Avaliadores integrados para IA generativa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilidade no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orquestração de transferência de agentes](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar o Microsoft Copilot harness com agentes de prompt (versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do Microsoft Copilot harness e resiliência de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do Microsoft Copilot harness no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de mecanismo personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Visão geral do rastreamento de agentes e considerações de custo](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->