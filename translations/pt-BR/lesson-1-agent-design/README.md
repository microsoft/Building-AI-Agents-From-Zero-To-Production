# Lição 1: Design de agentes de IA

Nesta lição, você vai projetar um assistente para a primeira semana de trabalho de um desenvolvedor. Você escolherá o tipo de agente, decidirá quem será responsável pelo roteamento entre especialistas e associará cada tarefa de integração às ferramentas e aos dados necessários.

> **Antes de começar o curso.** Esta primeira lição é conceitual — não há código para executar.
> A partir da [Lição 2](../lesson-2-agent-development/README.md) , você precisará de uma assinatura do **Azure
> com acesso ao** e de um modelo implantado no **Microsoft Foundry**, para tarefas de programação, **`gpt-5.1` modelo**
> (`gpt-5-codex` para tarefas de programação,), **Python 3.12+**, e da **CLI do Azure**
> (`az login`). Consulte [O que você precisa](../README.md#what-you-need) no README do curso para ver a
> lista completa e os links.

## O que são agentes de IA?

![O que são agentes de IA?](../../../translated_images/pt-BR/what-are-ai-agents.47a544a1d03481ab.webp)

Um agente usa um modelo e instruções para decidir como realizar uma tarefa. Por exemplo, quando uma nova pessoa contratada pergunta “Quem gerencia minha equipe?”, o agente de funcionários deve consultar a resposta, não adivinhá-la.

- **Modelo e instruções:** O modelo interpreta a solicitação; as instruções explicam sua função e quando consultar o diretório.
- **Ferramentas:** Uma ferramenta permite que o agente faça algo fora do modelo, como pesquisar um arquivo ou consultar uma API sobre problemas em aberto.
- **Estado da conversa:** O estado mantém o contexto entre turnos. Para lembrar algo entre conversas separadas, é necessário projetar explicitamente o armazenamento e a recuperação; isso não acontece automaticamente.

## Como escolher um tipo de agente

Antes de escolher as ferramentas, decida quanto do agente você precisa controlar. A Microsoft descreve os
tipos de agente em cada plataforma, então um agente de prompt do Foundry e um agente declarativo do Microsoft 365
não são nomes intercambiáveis. Comece com esta pergunta de produção: **quem é responsável pela orquestração
e pelo runtime — a Microsoft ou você?** Orquestração é a lógica que escolhe a próxima chamada ao modelo,
ferramenta, especialista ou etapa de aprovação. Hospedagem gerenciada não significa necessariamente que a Microsoft seja responsável por essa
lógica: um agente hospedado executa seu código em uma infraestrutura gerenciada pelo Foundry.

### Comece pela plataforma e pelos limites de responsabilidade

Use esta visão geral para ajustar o nível de controle ao seu cenário de integração, em vez de
escolher a opção mais flexível por padrão.

| Plataforma e opção | O que você fornece | Quem é responsável pela orquestração e execução? | Escolha quando |
|---|---|---|---|
| **Foundry Agent Service: agente de prompt** | Um modelo, instruções e ferramentas compatíveis, salvos como uma configuração com controle de versões | O Foundry executa o agente e coordena o modelo e as ferramentas; você o invoca por meio da Responses API | As instruções e ferramentas compatíveis dão conta da tarefa, sem código de runtime personalizado |
| **Foundry Agent Service: agente de prompt baseado em voz** | A configuração do agente de voz | O Foundry gerencia a orquestração; os clientes se conectam por meio do Voice Live | Você precisa de interação falada em tempo real sem hospedar a orquestração de voz |
| **Foundry Agent Service: agente hospedado** | Seu código e framework, empacotados como um contêiner | Você é responsável pela lógica do aplicativo; o Foundry fornece o endpoint, a identidade, o dimensionamento, as sessões e a observabilidade | Você precisa de orquestração personalizada, middleware, estado, ramificações, aprovações humanas ou fluxos com vários agentes |
| **Microsoft 365 Copilot: agente declarativo** | Instruções, conhecimento e ações | O Copilot fornece seu orquestrador e modelos, sem exigir hospedagem de mecanismo adicional | Você quer estender o Copilot dentro da orquestração e dos controles do Microsoft 365 existentes |
| **Microsoft 365 Copilot: agente de mecanismo personalizado** | Seus modelos e sua orquestração | Você é responsável pelo mecanismo e organiza a hospedagem fora do Microsoft 365 | Você precisa de fluxos de trabalho complexos ou autônomos, ou de colaboração entre agentes |

Este curso usa o **Microsoft Foundry**. Um agente hospedado pode usar Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ou outro framework; o contêiner é o limite de implantação,
não uma exigência de usar uma biblioteca específica de orquestração. A resiliência de longa duração para agentes
hospedados ficou disponível em geral em **28 de outubro de 2026**. Essa disponibilidade não torna todos os aplicativos resilientes automaticamente:
inclua a recuperação e o tratamento de ações duplicadas no seu projeto.

Chamar a **Responses API diretamente** é outra opção quando seu aplicativo é responsável pela
definição e não precisa de um recurso de agente salvo. Não confunda esse padrão com a implantação de um
agente de prompt com controle de versões ou de um aplicativo hospedado. Os fluxos de trabalho declarativos do Foundry (em versão prévia) foram descontinuados
em **1º de dezembro de 2026**; para novos fluxos de trabalho personalizados; use orquestração baseada em código com o Microsoft
Agent Framework em um agente hospedado.

### Considere o harness do Microsoft Copilot como uma opção de runtime

O **harness do Microsoft Copilot** fornece um ciclo de agente gerenciado pela Microsoft. Ele escolhe as etapas conforme o
trabalho avança, chama ferramentas, aplica habilidades reutilizáveis, trabalha com arquivos em uma área restrita e
delegar tarefas delimitadas a subagentes integrados. Ele não é um quarto tipo de agente do Foundry.

No Foundry, o harness entrou em **versão prévia pública em 28 de outubro de 2026**. Selecione-o para um
**agente de prompt** que precise executar tarefas com várias etapas, ferramentas, habilidades, arquivos ou comandos sem que sua
equipe precise operar o ciclo. O recurso continua sendo um agente de prompt, invocado pelo endpoint
Responses API específico do agente. Seus recursos incluem ferramentas de sistema de arquivos, shell, busca na Web e subagentes,
habilidades empacotadas em `SKILL.md` pastas e ferramentas MCP compatíveis. Cada conversa tem um espaço de trabalho
isolado separado.

> **Ponto principal:** No Foundry, selecione o harness do Microsoft Copilot **(em versão prévia)** somente ao
> criar o agente; não há suporte para alternar um agente existente. Não há suporte para usar seu próprio modelo com esse
> runtime. A Microsoft não recomenda a versão prévia para cargas de trabalho de produção.

Compare os dois runtimes no [laboratório de agentes salvos](../lesson-2-agent-development/saved-agents/README.md):
primeiro, peça a um agente de prompt padrão uma lista de verificação; depois, peça ao harness para salvar uma e lê-la no turno seguinte.

O Copilot Studio também oferece o harness do Microsoft Copilot junto com seu harness padrão.
A criação em linguagem natural **(em versão prévia)** substitui a criação explícita de tópicos; as habilidades substituem as
ferramentas de prompt, e os hooks substituem os tópicos para o comportamento do ciclo de vida. Inclui o Code
Interpreter nativo e memória **(em versão prévia)**, com cobrança baseada no uso em **Copilot Credits**.
A versão prévia de atualização do **(Studio)** pode criar um novo agente harness a partir de um agente padrão; não
presuma que os limites de seleção do Foundry se aplicam da mesma forma em todas as plataformas.

### Mantenha as decisões de produção separadas

Escolha um ciclo gerenciado pela Microsoft quando o comportamento compatível for suficiente. Escolha um agente hospedado
quando precisar ser responsável pelo framework, pela orquestração, pelo middleware, pelas dependências ou pelo modelo de processo.
Em ambos os casos, revise as identidades, as permissões das ferramentas, os limites de aprovação, o rastreamento e os custos antes da
implantação. Um runtime gerenciado não elimina sua responsabilidade pelo que as ferramentas fazem.

Para usuários do Microsoft 365, os agentes declarativos herdam os controles de segurança, conformidade e
IA responsável do Microsoft 365. Os agentes de mecanismo personalizado dão controle a você, mas deixam sob sua responsabilidade a segurança
e a conformidade do mecanismo. Os agentes do Foundry também podem ser publicados no Microsoft
Teams e no Microsoft 365 Copilot: onde os usuários encontram um agente não determina quem é responsável pelo mecanismo.

> **Ponto principal:** Quer que a Microsoft execute o ciclo de decisão? Escolha um agente declarativo ou um agente de
> prompt do Foundry; considere a versão prévia do harness do Copilot **(em versão prévia)** no Foundry somente depois de aceitar os termos da
> versão prévia. Precisa ser responsável por esse ciclo? Escolha um agente de mecanismo personalizado ou um agente hospedado do Foundry.

### Por que este curso usa um agente hospedado

Seu Agente de Integração de Desenvolvedores abrange as responsabilidades de **Pesquisa de Funcionários**, **Recomendação de Tarefas** e
**Assistente de Código** . O Microsoft Agent Framework permite que você controle o roteamento, as
transferências e a orquestração multiagente, em vez de depender de um ciclo gerenciado fixo. **É por
isso que a Lição 4 implanta um agente hospedado.** Essa implantação começa deliberadamente com um único agente que usa ferramentas para pesquisa de funcionários, aprendizagem e programação, não com o fluxo de trabalho completo de especialistas; as Lições 2 e 3
ensinam transferências, e a Lição 7 adiciona pares conectados em rede. Um agente hospedado mantém esse caminho para uma orquestração personalizada
sem exigir que você gerencie a infraestrutura de hospedagem.
sem exigir que você gerencie a infraestrutura de hospedagem.

## Nosso caso de uso de agente de IA

![O que vamos desenvolver?](../../../translated_images/pt-BR/what-are-we-building.1ff3b9a752eb8570.webp)

Neste curso, vamos desenvolver um aplicativo de agente de IA que ajuda novos desenvolvedores a se integrarem à nossa equipe de desenvolvimento de agentes de IA.!

Antes de iniciar qualquer trabalho de desenvolvimento, o primeiro passo para criar um aplicativo de agente de IA bem-sucedido é definir cenários claros sobre como esperamos que os usuários interajam com nossos agentes de IA.

Para este aplicativo, vamos trabalhar com estes cenários:

**Cenário 1**:  Uma nova pessoa contratada ingressa na organização e quer saber mais sobre a equipe da qual fará parte e como entrar em contato com ela.

**Cenário 2:** Uma nova pessoa contratada quer saber qual seria a melhor primeira tarefa para começar a realizar.

**Cenário 3:** Uma nova pessoa contratada quer reunir recursos de aprendizagem e exemplos de código para começar a concluir essa tarefa.

## Identificação das ferramentas e dos serviços

Agora que definimos esses cenários, o próximo passo é mapeá-los para as ferramentas e os serviços de que nossos agentes de IA precisarão para concluir essas tarefas.

Esse processo faz parte da Engenharia de Contexto, pois vamos nos concentrar em garantir que nossos agentes de IA tenham o contexto certo no momento certo para concluir as tarefas.

Vamos analisar cada cenário e aplicar um bom design de agentes, listando a tarefa, as ferramentas e os resultados desejados de cada agente.

![Design dos agentes](../../../translated_images/pt-BR/agent-design.07edb7ae37f47803.webp)

### Cenário 1 — Agente de pesquisa de funcionários

**Tarefa** -   Responder a perguntas sobre os funcionários da organização, como data de admissão, equipe atual, localidade e cargo anterior.

**Ferramentas** - Repositório de dados com a lista atual de funcionários e o organograma

**Resultados** - Capacidade de recuperar informações do repositório de dados para responder a perguntas gerais sobre a organização e a perguntas específicas sobre funcionários.

### Cenário 2 — Agente de recomendação de tarefas

**Tarefa** - Com base na experiência de desenvolvimento da nova pessoa contratada, sugerir de 1 a 3 problemas nos quais ela possa trabalhar.

**Ferramentas** - Servidor MCP do GitHub para obter problemas em aberto e criar um perfil de desenvolvedor

**Resultados** - Associar os commits recentes visíveis de um desenvolvedor a problemas em aberto em um repositório especificado por ele. Se o histórico disponível for curto demais para fazer uma recomendação, explicar o que está faltando.

### Cenário 3 — Agente assistente de código

**Tarefa** - Com base nos problemas em aberto recomendados pelo agente de “Recomendação de tarefas”, pesquisar e fornecer recursos, além de gerar trechos de código para ajudar o funcionário.

**Ferramentas** - Microsoft Learn MCP para encontrar recursos; um modelo de programação para gerar trechos de código personalizados.

**Resultados** - Se você pedir mais ajuda com programação, o fluxo de trabalho usa o Microsoft Learn MCP para
encontrar recursos e, em seguida, encaminha a tarefa ao agente de programação para gerar trechos com explicações.
O exemplo de programação fornecido gera código com o modelo; ele não executa esse código no Code
Interpreter.

## Arquitetura do nosso aplicativo de agente

Agora que definimos cada um dos nossos agentes, vamos criar um diagrama de arquitetura que nos ajude a entender como cada agente trabalhará em conjunto ou separadamente, dependendo da tarefa:

![Arquitetura do agente](../../../translated_images/pt-BR/agent-architecture.4fd5efa371e77a3c.webp)

Na Lição 2, o recomendador de tarefas do GitHub é executado separadamente. Copie um problema recomendado para o fluxo de trabalho de integração se quiser ajuda para pesquisá-lo ou programá-lo. O próprio fluxo de trabalho faz o roteamento entre os especialistas em funcionários, aprendizagem e programação.

## Próximas etapas

Agora que projetamos cada agente e nosso sistema de agentes, vamos à próxima lição, na qual desenvolveremos cada um desses agentes.!

## Recursos

- [Visão geral do Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompt no Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar o harness do Microsoft Copilot com agentes de prompt (versão prévia)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anúncio do harness do Microsoft Copilot e resiliência de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes com tecnologia do harness do Microsoft Copilot no Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos e de mecanismo personalizado para o Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integração do Microsoft Agent Framework com o Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Descontinuação e migração dos fluxos de trabalho declarativos do Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resiliência para agentes hospedados de longa duração](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Próxima:** [Lição 2 — Desenvolvimento de agentes](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->