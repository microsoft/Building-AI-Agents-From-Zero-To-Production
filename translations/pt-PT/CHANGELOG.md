# Registo de alterações

Todas as alterações dignas de nota a **Criar agentes de IA: do zero à produção** estão documentadas aqui.

O formato baseia-se no [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Este curso é um currículo em constante evolução, e não um pacote de software com versões, pelo que as entradas estão agrupadas
pela data em que um conjunto de alterações foi integrado, e não por um número de versão semântica.

## 10 de dezembro de 2026

- Adicionado [Lição 8: Agentes alojados no seu próprio cluster AKS](./lesson-8-hosted-agents-on-aks/README.md)
  para a **pré-visualização** opção de utilização do seu próprio AKS. Abrange quando a escolher, o modelo operacional e as identidades partilhados, as limitações da pré-visualização
  incluindo a impossibilidade de implementar código-fonte, pelo que é necessária uma (imagem de contentor
  , a rede e as permissões, e um passo a passo para implementar, invocar e monitorizar). Inclui um agente de exemplo baseado num contentor com um
  que utiliza `azure.yaml` , e uma
  `agentHosting`ferramenta offline `aks_preflight.py` que verifica um cluster AKS face aos
  requisitos documentados. Inclui uma nova `aks-hosted-agents` competência e testes offline. O
  agente de exemplo e a respetiva imagem de contentor foram executados numa `gpt-5.1` implementação ativa fora do AKS.
  O aprovisionamento do cluster, a implementação no AKS e a monitorização seguem o Microsoft Learn e o exemplo oficial
  e não foram executados de ponta a ponta, porque requerem uma subscrição com a pré-visualização ativada e
  nós Kata com custos associados.
- Adicionado um laboratório de [agente com prompt guardado e ambiente de execução do Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Os formandos podem comparar uma definição de prompt com versões, um ambiente de execução de pré-visualização com um espaço de trabalho de ficheiros por conversa e o runtime Python alojado existente. O exemplo do ambiente de execução permite ler e
  escrever ficheiros/sem ativar comandos da shell, obtenção de conteúdo da Web ou subagentes.
  Atualizados os exemplos executáveis para componentes do SDK compatíveis e com versões fixas. Corrigidos o registo do DevUI, a indexação do arquivo de vetores, as entradas de avaliação, a implementação alojada, a reprodução de conversas do ChatKit, a deteção autenticada do Toolbox e o processamento de pedidos e
- respostas A2A.
  Expandido o
  CI do curso/da compilação de bytes e das ligações nos documentos alterados para testes de contratos em runtime, verificações do frontend, compilações de contentores que iniciam os agentes alojados da Lição 4 e os agentes AKS da Lição 8, verificações das definições azd e de todo o Markdown mantido.
- Os pedidos de pull e as execuções semanais não necessitam de credenciais do Azure. Um teste smoke manual separado pode ter como alvo uma implementação alojada existente, com prompt predefinido ou do ambiente de execução gerido. Os [fluxos de trabalho do GitHub Actions](./README.md#validate-the-samples) são verificados com o actionlint, incluindo os modelos de implementação e avaliação da Lição 13. A primeira execução alojada no GitHub detetou dois defeitos que as execuções locais não conseguiram detetar: o lychee 0.24 voltou a empacotar o seu arquivo, pelo que o verificador de ligações passou para a versão
  2.9.0, e as sondas do contentor
  tentam agora novamente após qualquer erro de ligação, porque o Docker no Linux repõe uma ligação a uma porta publicada até o servidor dentro do contentor estar à escuta.
  Alargado o Dependabot para além do GitHub Actions, abrangendo os sete conjuntos de requisitos Python com versões fixas, o frontend do ChatKit e as imagens base dos contentores. As atualizações são agrupadas em pedidos de pull semanais, após um período de espera de sete dias, para que o fluxo de trabalho de validação do curso as teste antes da integração.
  A cadeia de ferramentas validada foi atualizada para
  azd 1.40.2
  e para a
  extensão Foundry agents 1.3.1 `lychee-action` anterior. Os pedidos de pull testam essas versões fixas. A execução semanal também testa a versão mais recente do azd e da
  extensão, que é o método de instalação ensinado nas lições, para que uma nova versão a montante seja detetada antes de chegar aos formandos. O pacote
  não inclui a extensão Beta evaluations
- , utilizada por
  ou a extensão Beta dataset
  , utilizada por
- ; as lições que precisam delas instalam-nas explicitamente. **Uma execução de instalação limpa mostrou que os comandos de conjuntos de dados usados na limpeza da Lição 9 não passavam a verificação da documentação até a extensão ser fixada numa versão.** Adicionados testes offline dos contratos do repositório. A execução da verificação de CI com um manifesto deliberadamente inválido mostrou que **não verifica se existe um ponto de entrada para implementação de código, pelo que os testes verificam a pasta do projeto, o ponto de entrada, o Dockerfile e as variáveis documentadas de cada definição azd. Também falham se um conjunto de testes não estiver integrado na CI e analisam o código-fonte à procura de modelos descontinuados, clientes legados e identificadores ou segredos ativos. Cada regra foi confirmada como falhando perante uma violação introduzida intencionalmente, sem imprimir o valor correspondente.**
  (Adicionada uma verificação da documentação, `1.0.0-beta.22`)que resolve os
  comandos nos exemplos `azd ext install microsoft.foundry`Markdown e nos blocos do GitHub Actions
  face à versão instalada da CLI
  `microsoft.foundry` e falha
  (`azure.ai.evaluations`se encontrar um subcomando ou uma opção desconhecidos. É executada em CI com as versões da extensão fixadas em `azd ai eval`) e, semanalmente, com a versão mais recente, para que uma opção renomeada seja detetada
  (`azure.ai.dataset`antes de um formando se deparar com o problema. A última execução local, numa configuração azd limpa que continha apenas as extensões fixadas, verificou 337 comandos, `azd ai dataset`)em 64 distintos
  sem encontrar comandos desatualizados. Uma verificação anterior de um documento
  com seis erros introduzidos intencionalmente comunicou os seis.
- Documentado o ciclo de vida dos modelos e adicionado um controlo semanal. O Microsoft Learn indica que (`tests/test_repository_contracts.py`)será descontinuado
  a 17 de março de 2027 e que `azd ai agent doctor --local-only` será descontinuado
  a 13 de julho de 2027, pelo que o README raiz e o
  agora o indicam e
  explicam como mudar para um modelo mais recente.
  lê o calendário de
- descontinuação do Learn, identifica todos os modelos mencionados no código-fonte e emite um aviso 180 dias antes da descontinuação, falhando 60 dias antes. É executado segundo o calendário semanal, e não nos pedidos de pull. Os modelos do curso `.github/scripts/check_azd_docs.py`não foram alterados e continuam a exigir uma decisão antes dessas datas. `azd` Executadas as Lições 1–7 num projeto ativo do Microsoft Foundry
  e corrigidos os problemas encontrados. `run:` O cliente da Lição 7 lê agora o Agent Card A2A antes de contactar o servidor, e o servidor já não repete a resposta final. A primeira execução smoke ativa do agente alojado da Lição 4 respondeu a um pedido fora do âmbito, pelo que as instruções de âmbito foram reforçadas e o conjunto completo de testes smoke passa agora. Um exemplo da Lição 2 que requer um token pessoal do GitHub não foi executado, e os passos da Lição 5 para utilização do próprio armazenamento e do anfitrião de capacidades não foram testados em ambiente ativo. `--help`Adicionada
  Lição 9: Otimizador de agentes
  `.github/azd-extensions.txt`pré-visualização
  , com um ciclo de otimização orientado por avaliações e revisão de candidatos. O melhor resultado em ambiente ativo melhorou a pontuação medida, mas ajustou-se em excesso ao pequeno conjunto de dados, pelo que a lição exige uma avaliação com dados reservados antes da utilização.
  Adicionada (Lição 10: Rotinas) pré-visualização
  , com execuções agendadas e acionadas por eventos, histórico de execuções, gestão do ciclo de vida e limpeza. As rotinas pontuais e de cron de cinco minutos foram testadas em ambiente ativo; os percursos acionados por eventos continuam documentados, mas não foram verificados.
- Adicionada `gpt-5-codex` Lição 11: Agentes de voz
  , que abrange o percurso de voz gerido de disponibilidade geral e os limites da pré-visualização em torno de funcionalidades em tempo real, telefonia e funcionalidades relacionadas. Os clientes de texto digitado e WAV foram testados em ambiente ativo; uma instalação limpa `gpt-5.1` e a entrada de microfone continuam por verificar. `AGENTS.md` Adicionada
  Lição 12: Monitorização em produção `.github/scripts/check_model_lifecycle.py` , que abrange rastreios do Application Insights, KQL e avaliação contínua. As consultas finais filtradas de execuções, volume e erros foram novamente executadas em ambiente ativo e contam os intervalos do agente no servidor uma única vez.
  Adicionada
  Lição 13: CI
  CD para agentes
- , com modelos do GitHub Actions (`gpt-5.1`) para verificações offline de pedidos de pull, testes smoke em preparação, portas de avaliação, promoção e reversão. Os comandos foram repetidos num projeto temporário; não foi executada uma
  execução alojada no GitHub.
  Adicionada
  Lição 14: Memória e competências
  pré-visualização
  , que abrange memória entre conversas, isolamento de utilizadores, eliminação de memória e competências reutilizáveis com versões. Os fluxos de trabalho do SDK foram testados em ambiente ativo; as operações da
- CLI continuam por verificar. [2 de dezembro de 2026](./lesson-9-agent-optimizer/README.md) (Adicionada)A escolha do tipo de agente
  na Lição 1: agentes de prompt do Foundry, agentes de prompt baseados em voz e agentes alojados;
  chamadas diretas à API Responses; agentes declarativos e de motor personalizado do Microsoft 365 Copilot; e o ambiente de execução do Microsoft Copilot como opção de runtime, não como outro tipo de agente.
- Breves ligações nas Lições 4–7 que explicam por que motivo o Developer Onboarding Agent utiliza um agente alojado, como os toolboxes abrangem vários tipos de agente e em que diferem os subagentes integrados dos pares A2A em rede. [Uma comparação para produção, um item de lista de verificação de governação de runtime e um exercício de classificação de cenários na Lição 5, além de ligações para fontes atuais em todas as lições.](./lesson-10-routines/README.md) (Alterado)Validada a atualização com base na documentação da Microsoft de
  2 de dezembro de 2026
  O ambiente de execução do Microsoft
- Copilot no Foundry continua em [pré-visualização](./lesson-11-voice-agents/README.md)com seleção apenas durante a criação, sem suporte para modelos próprios e sem recomendação para produção.
  Distingue a
  pré-visualização de atualização do Copilot Studio `azd deploy` que cria um novo agente do ambiente de execução a partir de um
- agente padrão, da escolha do runtime do Foundry, disponível apenas durante a criação. [Corrigidas as orientações legadas:](./lesson-12-production-monitoring/README.md)Azure AI User → Foundry User
  gratuito
  rastreamento sempre ativo →
- telemetria configurada explicitamente, com possíveis custos; migração em curso → o exemplo já migrado; e afirmações sobre o Code Interpreter → o exemplo de codificação fornecido, apenas com modelos. [Separadas as redes privadas da escolha básica de/armazenamento padrão: a utilização de redes virtuais próprias](./lesson-13-agent-cicd/README.md)é compatível com ambas. Mantida a distinção entre Hosted Agent e Capability Host.
  Assinalados os excertos anteriores do SDK Toolbox como históricos ou ilustrativos e adicionadas ligações às orientações de gestão atuais, sem alterar exemplos de código nem dependências fixadas. Clarificado que o guia de migração
  regista as assinaturas do SDK de julho, e não as versões atuais das dependências.
  `azd pipeline config` Substituído o marcador de posição sobre futuras opções de alojamento no README raiz pela descrição geral dos tipos de agente e alteradas para o passado as orientações sobre a descontinuação do GitHub Models.
- Reparadas as ligações para recursos do ChatKit e A2A que mudaram de localização, ligada a documentação MCP do Learn em vez do respetivo ponto final programático e removida da Lição 4 uma entrada inexistente do plano de implementação. [Preterido](./lesson-14-memory-and-skills/README.md) (Removidos)fluxos de trabalho declarativos do Foundry
  pré-visualização
  descontinuados em 1 de dezembro de 2026 `azd ai skill` Utilize uma orquestração

## baseada em código com o Microsoft Agent Framework num agente alojado. Isto não implica a descontinuação dos fluxos de trabalho do Agent Framework. Consulte as

### orientações de migração do serviço
- **continua a ser uma referência ao SDK de julho de 2026, e não um guia de alterações ao serviço.** 13 de julho de 2026
  Adicionada
  Higiene do repositório para partilha pública
- — reforçada
  com secções dedicadas a
- Python
  notebooks

### segredos
- sistemas operativos **e variantes de ficheiros env, mantendo todos os**. sob controlo de versões. Adicionados este
  , um guia para **(contribuidores)**, e ficheiros de competências do curso
  .
- Alterado **(Preparado o repositório para partilha pública: removidos identificadores pessoais e de ambientes ativos)**, nomes de contas, projetos, grupos de recursos e identidades
  da documentação publicada, e retirado do repositório o relatório interno de análise de lacunas da
- modernização **; o resumo destinado aos formandos encontra-se neste**, registo de alterações/.
  Uma atualização técnica, terminológica e curricular completa, alinhando o curso com a plataforma
  Microsoft Foundry 2026
- . Consulte/para obter detalhes da migração ao nível do código.
  Adicionada
- Lição 5 – Agentes alojados em produção
  : Hosted Agents versus Capability Hosts, utilização do seu próprio Cosmos DB
  Storage
- AI Search, memória e persistência de threads,
  fluxos de aprovação de MCP alojado e uma lista de verificação de governação.
- Lição 6 – Microsoft Toolbox
  : definir ferramentas uma vez e geri-las

### centralmente, além de um exemplo executável de utilização / que acede a um toolbox através de um
- **único ponto final MCP. (Lição 7 – Multiagentes e A2A) : expor um agente através do protocolo aberto.** Agent-to-Agent
  A2A
  e consumir um agente remoto como par [. Validado em ambiente ativo, de ponta a ponta.](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` O Task Recommendation Agent

## implementa o Cenário 2 da Lição 1, utilizando o servidor MCP remoto do GitHub como ferramenta.

### Script de configuração do arquivo de vetores
- **: cria e preenche o arquivo de vetores** de que o agente de pesquisa de funcionários depende `.gitignore` anteriormente mencionado, mas em falta.
  Python / notebooks / segredos / sistemas operativos (variantes de ficheiros env `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)sob controlo de versões `*.env.example`
  registo de alterações `CHANGELOG.md`guia para `AGENTS.md` contribuidores/ficheiros de competências do curso
  ficheiros

### alterado
- Preparado o repositório para partilha pública: removidos identificadores pessoais e de ambientes ativos
  (nomes de contas, projetos, grupos de recursos e identidades) modernização
  modernização/análise de lacunas (o resumo destinado aos formandos encontra-se neste
  registo de alterações).

## [2026 Foundry modernisation]

Uma atualização técnica, terminológica e curricular completa, alinhando o curso com a plataforma
**Microsoft Foundry 2026** Consulte `MIGRATION-GUIDE.md` para obter detalhes da migração ao nível do código.

### Adicionada
- **Lição 5 – Agentes alojados em produção** (`lesson-5-hosted-agents-production/`)Hosted Agents versus
  Capability Hosts, utilização do seu próprio Cosmos DB / Storage / AI Search, memória e persistência de threads,
  fluxos de aprovação de MCP alojado e uma lista de verificação de governação.
- **Lição 6 – Microsoft Toolbox** (`lesson-6-toolbox/`)definir ferramentas uma vez e geri-las
  centralmente, além de um exemplo executável de utilização (`toolbox_agent.py`) que acede a um toolbox através de um
  único ponto final MCP.
- **Lição 7 – Multiagentes e A2A** (`lesson-7-multi-agent-a2a/`)expor um agente através do protocolo aberto
  Agent-to-Agent (A2A) e consumir um agente remoto como par (`a2a_server.py`) Validado em ambiente ativo, de ponta a ponta.
  (`a2a_client.py`)O Task Recommendation Agent
- **implementa o Cenário 2 da Lição 1, utilizando o servidor MCP remoto do GitHub como ferramenta.** (`lesson-2-agent-development/task-recommendation-agent.py`):
  Script de configuração do arquivo de vetores
- **cria e preenche o arquivo de vetores** (`setup_vector_store.py`)de que o agente de pesquisa de funcionários depende
  anteriormente mencionado, mas em falta (para).
- **Teste de fumo de CI + verificação estática** (`.github/workflows/smoke-test-hosted-agent.yml`): uma `static` tarefa é executada
  `py_compile` e markdown-link-check em cada PR/push; uma `smoke` tarefa executa o Teste de Fumo de IA
  ação é executada contra um agente alojado e implementado (OIDC, `workflow_dispatch`).
- **Pré-requisitos e orientações de configuração** adicionados a cada lição e ao README raiz
  (Python 3.12+, `az login`, orientações sobre modelos, custos e limpeza).
- **Novo documento de referência**: `MIGRATION-GUIDE.md`.

### Alterações
- **Mudança de marca**: *Azure AI Foundry* → **Microsoft Foundry** em todo o curso.
- **Migração do SDK** para a API atual do Microsoft Agent Framework — os exemplos utilizam agora
  `agent-framework` `1.2.0` com `FoundryChatClient` e a **Responses API**, substituindo os
  anteriores `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` padrões.
- **Dependências fixadas**: `requirements.txt` agora fixa `agent-framework`, `agent-framework-foundry`
  e pacotes relacionados, em vez de instalar pré-lançamentos sem versões fixadas, tornando os exemplos reproduzíveis.
- **Variáveis de ambiente** alinhadas em `deploy.py`, `agent.yaml`, `main.py` e os
  `.env.example` ficheiros.
- Diagramas de arquitetura do README e o agente/catálogo de cenários reescrito para corresponder ao código disponibilizado.

### Corrigido
- Corrigida a ligação quebrada no README raiz para a Lição 4 (`lesson-4-agentdeployment`).
- Criado o README anteriormente vazio da Lição 3 (avaliações + observabilidade).
- Substituído o padrão obsoleto `asyncio.get_event_loop().run_until_complete` no
  agente de recomendações de aprendizagem.

### Descontinuado / Removido
- Removida toda a utilização dos modelos descontinuados **GPT-4o / GPT-4.1** modelos. Os exemplos de chat e avaliação utilizam agora
  **gpt-5.1**; os exemplos de programação utilizam **gpt-5-codex**.
- Documentado que **GitHub Models** será descontinuado (30 de julho de 2026); o curso disponibiliza todos os modelos
  através do Microsoft Foundry e não depende do GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->