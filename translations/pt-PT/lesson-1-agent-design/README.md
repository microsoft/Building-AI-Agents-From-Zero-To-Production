# Lição 1: Conceção de agentes de IA

Nesta lição, irá conceber um assistente para a primeira semana de trabalho de um programador. Irá escolher o tipo de agente, decidir quem é responsável pelo encaminhamento entre especialistas e associar cada tarefa de integração às ferramentas e aos dados de que necessita.

> **Antes de começar o curso.** Esta primeira lição é conceptual — não há código para executar.
> A partir da [Lição 2](../lesson-2-agent-development/README.md) irá precisar de: uma subscrição do **Azure
> com acesso ao** Microsoft Foundry **e um**, modelo **`gpt-5.1` implementado**
> (`gpt-5-codex` para tarefas de programação), **Python 3.12+**, e a **CLI do Azure**
> (`az login`). Consulte [O que precisa](../README.md#what-you-need) no README do curso para obter a
> lista completa e as ligações.

## O que são agentes de IA?

![O que são agentes de IA?](../../../translated_images/pt-PT/what-are-ai-agents.47a544a1d03481ab.webp)

Um agente utiliza um modelo e instruções para decidir como realizar uma tarefa. Por exemplo, quando um novo funcionário pergunta «Quem gere a minha equipa?», o agente de funcionários deve procurar a resposta, não adivinhá-la.

- **Modelo e instruções:** O modelo interpreta o pedido; as instruções explicam qual é a sua função e quando deve consultar o diretório.
- **Ferramentas:** Uma ferramenta permite ao agente fazer algo fora do modelo, como pesquisar um ficheiro ou consultar uma API sobre problemas em aberto.
- **Estado da conversa:** O estado mantém o contexto entre turnos. Para guardar algo entre conversas separadas, é necessário conceber explicitamente o armazenamento e a recuperação; isso não acontece automaticamente.

## Escolher um tipo de agente

Antes de escolher as ferramentas, decida até que ponto precisa de ser responsável pelo agente. A Microsoft descreve os tipos de agente
em cada plataforma; por isso, um agente de prompt do Foundry e um agente declarativo do Microsoft 365
não são designações intercambiáveis. Comece por esta pergunta de produção: **quem é responsável pela orquestração
e pelo runtime — a Microsoft ou a sua equipa?** A orquestração é a lógica que escolhe a chamada seguinte ao modelo, a
ferramenta, o especialista ou a etapa de aprovação. O alojamento gerido não significa necessariamente que a Microsoft seja responsável por essa
lógica: um agente alojado executa o seu código na infraestrutura gerida pelo Foundry.

### Comece pela plataforma e pelos limites de responsabilidade

Utilize esta visão geral para adequar o nível de controlo ao seu cenário de integração, em vez de
escolher por predefinição a opção mais flexível.

| Plataforma e opção | O que fornece | Quem é responsável pela orquestração e execução? | Escolha esta opção quando |
|---|---|---|---|
| **Foundry Agent Service: agente de prompt** | Um modelo, instruções e ferramentas suportadas, guardados como uma configuração com controlo de versões | O Foundry executa o agente e coordena o modelo e as ferramentas; a sua aplicação invoca-o através da Responses API | As instruções e as ferramentas suportadas são suficientes para a tarefa, sem código de runtime personalizado |
| **Foundry Agent Service: agente de prompt com voz** | A configuração do agente de voz | O Foundry gere a orquestração; os clientes ligam-se através do Voice Live | Precisa de interação falada em tempo real sem alojar a orquestração de voz |
| **Foundry Agent Service: agente alojado** | O seu código e framework, empacotados como um contentor | É responsável pela lógica da aplicação; o Foundry fornece o ponto final, a identidade, o dimensionamento, as sessões e a observabilidade | Precisa de orquestração personalizada, middleware, estado, ramificações, aprovações humanas ou fluxos com vários agentes |
| **Microsoft 365 Copilot: agente declarativo** | Instruções, conhecimento e ações | O Copilot fornece o seu orquestrador e os modelos, sem necessidade de alojar um motor adicional | Pretende alargar o Copilot dentro da orquestração e dos controlos existentes do Microsoft 365 |
| **Microsoft 365 Copilot: agente de motor personalizado** | Os seus modelos e a sua orquestração | É responsável pelo motor e organiza o alojamento fora do Microsoft 365 | Precisa de fluxos de trabalho complexos ou autónomos, ou de colaboração entre agentes |

Este curso utiliza o **Microsoft Foundry**. Um agente alojado pode utilizar o Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ou outro framework; o contentor é o limite de implementação,
não é obrigatório utilizar uma biblioteca de orquestração específica. A resiliência para agentes alojados de execução prolongada tornou-se geralmente disponível em
28 de outubro de 2026 **Os agentes**. Essa disponibilidade não torna automaticamente resiliente qualquer
aplicação: inclua no seu projeto a recuperação e o tratamento de ações duplicadas.

A utilização direta da **Responses API** é outra opção quando a sua aplicação é responsável pela
definição e não precisa de um recurso de agente guardado. Não confunda este padrão com a implementação de um agente de prompt com controlo de versões ou de uma aplicação alojada. Os fluxos de trabalho declarativos do Foundry em
pré-visualização (foram) retirados
em **1 de dezembro de 2026**; para novos fluxos de trabalho personalizados, utilize a orquestração baseada em código com o Microsoft
Agent Framework num agente alojado.

### Considere o ambiente de execução do Microsoft Copilot como uma opção de runtime

O **ambiente de execução do Microsoft Copilot** fornece um ciclo de agente gerido pela Microsoft. Escolhe as etapas à medida que o
trabalho avança, chama ferramentas, aplica competências reutilizáveis, trabalha com ficheiros numa área isolada e
delegue tarefas delimitadas a subagentes incorporados. Não é um quarto tipo de agente do Foundry.

No Foundry, o ambiente de execução entrou em **pré-visualização pública a 28 de outubro de 2026**. Selecione-o para um
**agente de prompt** que necessite de trabalho com várias etapas, ferramentas, competências, ficheiros ou comandos, sem que a sua
equipa tenha de gerir o ciclo. O recurso continua a ser um agente de prompt, invocado através do ponto final da Responses API específico do agente. As suas capacidades incluem ferramentas de
sistema de ficheiros, shell, obtenção de conteúdos da Web e subagentes, competências agrupadas em
pastas e ferramentas MCP compatíveis. Cada conversa tem uma `SKILL.md` área de trabalho isolada e independente.
Ponto principal

> **No Foundry, selecione o ambiente de execução do Microsoft Copilot:** em **(pré-visualização)** apenas ao
> criar o agente; não é possível mudar um agente existente. Não é possível utilizar o seu próprio modelo com
> este runtime. A Microsoft não recomenda a pré-visualização para cargas de trabalho de produção.

Compare os dois runtimes no [laboratório de agentes guardados](../lesson-2-agent-development/saved-agents/README.md):
primeiro, peça a um agente de prompt predefinido uma lista de verificação; em seguida, peça ao ambiente de execução para guardar uma e lê-la no turno seguinte.

O Copilot Studio também disponibiliza o ambiente de execução do Microsoft Copilot, além do seu ambiente de execução padrão.
A criação em linguagem natural **(em pré-visualização)** substitui a criação explícita de tópicos; as competências substituem as ferramentas de
prompt e os hooks substituem os tópicos para o comportamento do ciclo de vida. Inclui o Code Interpreter nativo e a memória
em **(pré-visualização)**, com faturação baseada na utilização em **Copilot Credits**.
A atualização do Studio **(em pré-visualização)** pode criar um novo agente com o ambiente de execução a partir de um agente padrão; não
parta do princípio de que os limites de seleção do Foundry se aplicam da mesma forma em todas as plataformas.

### Mantenha separadas as decisões de produção

Escolha um ciclo gerido pela Microsoft quando o comportamento suportado for suficiente. Escolha um agente alojado
quando precisar de controlar o framework, a orquestração, o middleware, as dependências ou o modelo de processo.
Em ambos os casos, reveja as identidades, as permissões das ferramentas, os limites de aprovação, o rastreio e os custos antes da
implementação. Um runtime gerido não elimina a responsabilidade pelo que as suas ferramentas fazem.

Para os utilizadores do Microsoft 365, os agentes declarativos herdam os controlos de segurança, conformidade e
IA Responsável do Microsoft 365. Os agentes de motor personalizado dão-lhe controlo, mas deixam a responsabilidade pela segurança e conformidade do motor a seu cargo. Os agentes do Foundry também podem ser publicados no Microsoft
Teams e no Microsoft 365 Copilot: o local onde os utilizadores encontram um agente não determina quem é responsável pelo seu motor.
Ponto principal

> **Quer que a Microsoft execute o ciclo de decisão? Escolha um agente declarativo ou um agente de prompt do Foundry; considere o ambiente de execução do Copilot:** em
> pré-visualização **(no Foundry apenas depois de aceitar as respetivas)** condições da pré-visualização. Precisa de controlar esse ciclo? Escolha um agente de motor personalizado ou um agente alojado do Foundry.
> Porque é que este curso utiliza um agente alojado

### O seu agente de integração de programadores abrange as responsabilidades de

Pesquisa de Funcionários **Recomendação de Tarefas**, **e** Assistente de Código
**. O Microsoft Agent Framework permite-lhe controlar o encaminhamento, as** transferências e a orquestração multiagente, em vez de depender de um ciclo gerido fixo.
É por **isso que a Lição 4 implementa um agente alojado
. Essa implementação começa deliberadamente com um único agente que utiliza ferramentas para pesquisa de funcionários, aprendizagem e programação, e não com o fluxo de trabalho completo de especialistas; as Lições 2–3.** ensinam transferências, e a Lição 7 acrescenta pares ligados em rede. Um agente alojado mantém aberto esse caminho para uma orquestração personalizada
sem exigir que faça a gestão da infraestrutura de alojamento.
O nosso caso de utilização de agente de IA
O que vamos construir?

## Neste curso, vamos criar uma aplicação com um agente de IA que ajuda novos programadores a integrarem-se na nossa equipa de desenvolvimento de agentes de IA

![Antes de começarmos a desenvolver, o primeiro passo para criar uma aplicação bem-sucedida com um agente de IA é definir cenários claros que descrevam como esperamos que os utilizadores trabalhem com os nossos agentes de IA.](../../../translated_images/pt-PT/what-are-we-building.1ff3b9a752eb8570.webp)

Para esta aplicação, vamos trabalhar com os seguintes cenários:!

Cenário 1

Um novo funcionário junta-se à nossa organização e quer saber mais sobre a equipa a que se juntou e como contactar os seus membros.

**Cenário 2**:  Um novo funcionário quer saber qual seria a melhor primeira tarefa para começar a realizar.

**Cenário 3:** Um novo funcionário quer reunir recursos de aprendizagem e exemplos de código para começar a realizar esta tarefa.

**Identificar as ferramentas e os serviços:** Agora que definimos estes cenários, o passo seguinte é associá-los às ferramentas e aos serviços de que os nossos agentes de IA precisarão para realizar estas tarefas.

## Este processo enquadra-se na categoria de engenharia de contexto, pois vamos concentrar-nos em garantir que os nossos agentes de IA têm o contexto adequado no momento certo para realizar as tarefas.

Vamos analisar os cenários um a um e aplicar boas práticas de conceção de agentes, enumerando a tarefa, as ferramentas e os resultados pretendidos de cada agente.

Conceção de agentes

Cenário 1 - Agente de pesquisa de funcionários

![Tarefa](../../../translated_images/pt-PT/agent-design.07edb7ae37f47803.webp)

### - Responder a perguntas sobre os funcionários da organização, como a data de entrada, a equipa atual, a localização e o último cargo.

**Ferramentas** - Arquivo de dados com a lista atual de funcionários e o organograma

**Resultados** - Conseguir obter informações do arquivo de dados para responder a perguntas gerais sobre a organização e a perguntas específicas sobre os funcionários.

**Cenário 2 - Agente de recomendação de tarefas** Tarefa

### - Com base na experiência do novo funcionário como programador, sugerir 1–3 problemas nos quais este possa trabalhar.

**Ferramentas** - Servidor MCP do GitHub para obter problemas em aberto e criar um perfil de programador

**Resultados** - Associar os commits recentes e visíveis de um programador a problemas em aberto num repositório indicado por este. Se o histórico disponível for demasiado curto para formular uma recomendação, explicar o que falta.

**Cenário 3 - Agente assistente de código** Tarefa

### - Com base nos problemas em aberto recomendados pelo agente de «Recomendação de tarefas», pesquisar e fornecer recursos, bem como gerar excertos de código para ajudar o funcionário.

**Ferramentas** - Microsoft Learn MCP para encontrar recursos; um modelo de programação para gerar excertos de código personalizados.

**Resultados** - Se pedir ajuda adicional com programação, o fluxo de trabalho utiliza o Microsoft Learn MCP para

**encontrar recursos e, em seguida, encaminha o pedido para o agente de programação, que gera excertos com explicações.** O exemplo de programação fornecido gera código com o modelo; não executa esse código no Code
Interpreter.
Arquitetar a nossa aplicação de agentes
Agora que definimos cada um dos nossos agentes, vamos criar um diagrama de arquitetura que nos ajudará a compreender como cada agente trabalha em conjunto e separadamente, consoante a tarefa:

## Arquitetura dos agentes

Na Lição 2, o recomendador de tarefas do GitHub é executado separadamente. Copie um problema recomendado para o fluxo de trabalho de integração se quiser obter ajuda para o pesquisar ou programar. O próprio fluxo de trabalho encaminha os pedidos entre os especialistas em funcionários, aprendizagem e programação.

![Próximos passos](../../../translated_images/pt-PT/agent-architecture.4fd5efa371e77a3c.webp)

Agora que concebemos cada agente e o nosso sistema de agentes, vamos avançar para a lição seguinte, onde desenvolveremos cada um destes agentes

## Recursos

Visão geral do Foundry Agent Service!

## Agentes de prompt no Foundry Agent Service

- [Utilizar o ambiente de execução do Microsoft Copilot com agentes de prompt](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [pré-visualização](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Anúncio do ambiente de execução do Microsoft Copilot e resiliência de agentes alojados (Agentes com tecnologia do ambiente de execução do Microsoft Copilot no Copilot Studio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Comparar agentes declarativos e de motor personalizado para o Microsoft 365 Copilot](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Retirada e migração dos fluxos de trabalho declarativos do Foundry](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Resiliência para agentes alojados de execução prolongada](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Seguinte](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Lição 2 — Desenvolvimento de agentes](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Seguinte:** [Lição 2 — Desenvolvimento de agentes](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->