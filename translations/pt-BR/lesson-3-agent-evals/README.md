# Lição 3: Avaliações de agentes com o Microsoft Foundry

Bem-vindo à terceira lição do curso **"Construindo agentes de IA do zero à produção"** !!

Na [Lição 2](../lesson-2-agent-development/README.md) você criou agentes. Nesta lição, você
aprenderá a responder a uma pergunta muito mais difícil: **eles são bons?** Colocar em produção um agente que
funciona é fácil; saber se ele roteia corretamente, mantém as respostas fundamentadas nos seus dados e usa suas
ferramentas adequadamente é o que diferencia uma demonstração de um sistema de produção.

Nesta lição, abordaremos:

- Por que a avaliação de agentes é importante e como ela difere dos testes tradicionais
- A diferença entre **observabilidade**, **testes de fumaça**, e **avaliações**
- O fluxo de trabalho multiagente que vamos medir
- Os avaliadores integrados do **Microsoft Foundry** (relevância, fundamentação, precisão de chamadas de ferramentas, utilização da saída das ferramentas)
- Um passo a passo do pipeline de avaliação em [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Como executá-lo e interpretar os resultados

---

## Por que avaliar agentes?

Um teste de unidade tradicional verifica se `add(2, 2) == 4`. Os agentes não funcionam assim: o mesmo
prompt pode gerar uma redação diferente a cada execução, as ferramentas podem ser chamadas em ordens diferentes e o
“correto” costuma ser uma questão de grau, não um valor booleano. Não é possível verificar correspondências exatas de strings.

Em vez disso, você avalia os agentes em **dimensões de qualidade** usando *avaliadores* (baseados em modelos, também
chamados de “LLM como juiz”) além de verificações determinísticas do uso de ferramentas. Isso informa, por exemplo:

- A resposta realmente abordou a pergunta? (**relevância**)
- A resposta é respaldada pelos dados recuperados ou o agente alucinou? (**fundamentação**)
- O agente chamou a ferramenta certa com os argumentos corretos? (**precisão de chamadas de ferramentas**)
- O agente realmente usou o que a ferramenta retornou? (**utilização da saída das ferramentas**)

### Três camadas complementares de qualidade

Essas técnicas não competem entre si: um agente de produção usa as três:

| Camada | Pergunta respondida | Custo | Quando é executada | Abordado em |
|-------|--------------------|------|--------------|------------|
| **Observabilidade / e rastreamento** | *O que o agente fez, passo a passo?* | A ingestão e a retenção de telemetria podem gerar cobranças | Continuamente em produção, após a configuração | Esta lição |
| **Testes de fumaça** | *O agente está acessível e segue seu prompt básico??* | Uma ou mais chamadas ao modelo em tempo real | Manualmente após a implantação neste curso | [Lição 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Avaliações** | *Quão **boas** são as respostas?* | Mais lentas; cobradas por uso do modelo | Sob demanda / Todas as noites / Antes do lançamento | Esta lição |

Os testes de fumaça respondem “quebrou?”; as avaliações respondem “é bom?”. Você precisa dos dois.

---

## Pré-requisitos

1. Concluiu a [Lição 2](../lesson-2-agent-development/README.md) (agentes + armazenamento vetorial).
2. Um projeto do **Microsoft Foundry** com a função **Foundry User** e uma implantação de chat para o avaliador. Confira os [pré-requisitos de avaliação na nuvem](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **CLI do Azure** autenticada: `az login`.
4. **Python 3.12+** e o ambiente virtual da Lição 2 ativado. Na raiz do repositório:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Reutilize as variáveis de ambiente da raiz do repositório `.env`:

   | Variável | Finalidade |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint do seu projeto do Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Lido pelos agentes em `FoundryChatClient` **e pelo auxiliar de avaliação.** Implantação do modelo em que os |
   | `FOUNDRY_MODEL` | agentes **são executados** por exemplo, (A implantação para solicitações de codificação `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | O diretório de funcionários, cujo armazenamento vetorial foi criado na Lição 2 (O padrão é `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Implantação do modelo usada |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | pelos avaliadores **O padrão é** (e, em seguida, `FOUNDRY_MODEL`Os próprios avaliadores são alimentados por um modelo, então `gpt-5.1`) |

> controla qual implantação fará a avaliação — ela não precisa ser o mesmo modelo que seus `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> agentes usam.
> O fluxo de trabalho que estamos avaliando

---

## Para avaliar algo, primeiro é preciso executá-lo. Esta lição reutiliza o fluxo de trabalho

Developer Onboarding **multiagente: um coordenador de**
triagem **encaminha o trabalho a três especialistas.** O fluxo de trabalho é criado com a orquestração de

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

handoff **do Microsoft Agent Framework. A** ideia principal para a avaliação é que
cada turno do agente é persistido no servidor **e identificado por um** . São esses IDs que enviamos ao serviço de avaliação.
`response_id`O pipeline de avaliação, passo a passo

---

## implementa um pipeline de seis etapas. Veja o que cada etapa faz

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) e por quê.
Etapa 1 — Execute o fluxo de trabalho e acompanhe os IDs de resposta

### O exemplo passa

nas opções padrão de cada agente e executa `store=True` . Para cada agente, registra cada `workflow.run(query, stream=True)`distinta. Um ID de resposta identifica uma resposta armazenada do modelo, não uma conversa inteira. As respostas persistidas são o material bruto `AgentResponseUpdate.response_id`para avaliação: você está avaliando respostas
reais *com formato de produção, não respostas* geradas novamente.
Etapa 2 — Resuma o que foi capturado

### Um resumo rápido exibe quantas respostas cada agente produziu, para que você possa confirmar se o fluxo de trabalho

realmente exercitou os agentes que pretende avaliar.
Etapa 3 — Busque as respostas finais

### Para cada agente, a última

é recuperada pelo cliente compatível com OpenAI do projeto `response_id` para que você possa visualizar o
texto que será avaliado. (`project_client.get_openai_client().responses.retrieve(...)`) Etapa 4 — Crie a avaliação
Uma avaliação é criada com quatro avaliadores integrados do Foundry:

### Avaliador

O que mede **Relevância**:

| A resposta atende à solicitação do usuário? | `evaluator_name` | Fundamentação |
|-----------|------------------|------------------|
| A resposta é respaldada pelos dados recuperados da | `builtin.relevance` | ferramenta |
| ou foi alucinada? | `builtin.groundedness` | Precisão de chamadas de ferramentas/As ferramentas corretas foram chamadas com os argumentos certos? (Utilização da saída das ferramentas)? |
| O agente realmente usou os resultados das ferramentas na resposta? | `builtin.tool_call_accuracy` | Cada avaliador é inicializado com a implantação indicada por |
| Por que esses quatro? | `builtin.tool_output_utilization` | Relevância e fundamentação medem a |

qualidade da resposta `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **os dois avaliadores de ferramentas medem o?** comportamento agêntico *— a parte que as métricas tradicionais de PLN ignoram completamente. Em um*; sistema multiagente que usa ferramentas, as métricas de ferramentas costumam revelar regressões que, de outra forma, passariam despercebidas.
> Etapa 5 — Execute a avaliação *As* s capturadas são passadas para
> como fonte de dados. O serviço

### reexecuta cada resposta armazenada por meio de todos os avaliadores.

Etapa 6 — Monitore e leia os resultados `response_id`Ao concluir, o exemplo imprime a contagem dos resultados e um `evals.runs.create(...)` — um link direto para o portal do Foundry, onde você pode inspecionar as pontuações de cada métrica,
as contagens de aprovação

### e reprovação, além das respostas avaliadas individualmente. Uma execução com falha ou cancelada gera um erro. O exemplo interrompe a sondagem após 15 minutos; isso

não
**`report_url`** cancela a execução na nuvem. Use o ID impresso para verificá-la no portal.
Execute-o/Por padrão, ele avalia a primeira consulta de exemplo **. Há mais duas consultas de exemplo para aprendizagem e programação** incluídas em

---

## — troque a variável

```bash
python lesson-3-agent-evals/agent-evals.py
```

para experimentar cenários de roteamento
(`"I'm new here! Has anyone worked at Microsoft here?"`)que exercitam mais agentes em uma única execução.
Fluxo esperado no console: `run_evaluation_workflow()` Observabilidade e rastreamento `query` As avaliações informam
quão boas

foram as respostas; a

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

## observabilidade

informa *o que aconteceu* para produzi-las. O script de avaliação usa IDs de resposta armazenados e não ativa o rastreamento nem precisa de um recurso do Application Insights. Para ativá-lo, conecte o Application Insights ao projeto, instale o exportador opcional no ambiente virtual e habilite-o uma vez em **, logo após construir** Use o rastreamento para investigar uma pontuação baixa: por exemplo, o agente de funcionários chegou a chamar a pesquisa de arquivos? Mantenha desativada a gravação de conteúdo confidencial quando trabalhar com dados reais de funcionários. A ingestão e a retenção de telemetria podem gerar cobranças. *De “executa” a “é bom”: como usar isso na prática*
Barreira antes do lançamento `create_agents`Execute avaliações em um conjunto fixo de consultas representativas antes de `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

promover um novo prompt ou modelo. Compare as pontuações com a versão anterior — trate uma queda como uma

---

## regressão.

- **Indicador noturno de qualidade.** Agende a avaliação para detectar desvios causados por alterações nos dados ou nas
  dependências.
  Combine com testes de fumaça
- **Execute o teste de fumaça da.** Lição 4
  em um endpoint implantado. Use avaliações programadas ou antes do lançamento para uma verificação de qualidade mais aprofundada; neste curso, nenhuma das verificações em tempo real é executada automaticamente a cada merge.
- **Observação sobre compatibilidade do SDK.** O exemplo usa o cliente OpenAI com escopo de projeto e o [contrato de avaliação de respostas armazenadas](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  . Ao seguir o passo a passo, mantenha as dependências fixadas do curso. Se uma métrica específica de ferramenta não tiver pontuação, verifique se a resposta realmente continha uma chamada à ferramenta ou a saída dela; uma resposta que contém apenas um handoff não é uma resposta completa.

---

## A biblioteca cliente da OpenAI pode emitir um aviso de descontinuação sobre a API Evals da OpenAI. Este exemplo chama o

endpoint do seu projeto do Foundry [e não](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions); use o guia do Microsoft Foundry acima para conhecer o contrato do serviço do Azure.

Próximos passos **A avaliação não termina no lançamento.**, A `api.openai.com`Lição 12

---

## avalia o tráfego em tempo real com avaliação contínua, a

Lição 9 [usa um conjunto de dados de avaliação para aprimorar um agente automaticamente na versão](../lesson-12-production-monitoring/README.md) prévia [, e a](../lesson-9-agent-optimizer/README.md) Lição 13 (transforma avaliações e testes de fumaça em barreiras para pull requests.)Recursos [Avaliar modelos e aplicativos de IA generativa](../lesson-13-agent-cicd/README.md) Microsoft Learn

---

## Avaliadores integrados para IA generativa

- [Observabilidade no Microsoft Foundry (Microsoft Agent Framework)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Orquestração de handoff de agentes](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Agentes de prompt no Foundry Agent Service](https://github.com/microsoft/agent-framework)
- [Usar o Microsoft Copilot harness com agentes de prompt](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [versão prévia](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Anúncio do Microsoft Copilot harness e resiliência de agentes hospedados](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Agentes com tecnologia do Microsoft Copilot harness no Copilot Studio (Comparar agentes declarativos e de mecanismo personalizado para o Microsoft 365 Copilot)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Visão geral do rastreamento de agentes e considerações sobre custos](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Uso do Microsoft Foundry em avaliações de agentes](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Documentação do Microsoft Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Visão geral do rastreamento de agentes e considerações sobre custos](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->