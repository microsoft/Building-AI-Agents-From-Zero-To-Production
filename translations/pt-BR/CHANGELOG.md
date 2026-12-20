# Registro de alterações

Todas as alterações notáveis em **Building AI Agents from Zero to Production** estão documentadas aqui.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Este curso é um currículo vivo, e não um pacote de software versionado; por isso, as entradas são agrupadas
pela data em que um conjunto de alterações foi integrado, e não por um número de versão semântica.

## 11 de dezembro de 2026

- Atualizada a imagem base pública do dev container para
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, mantendo o
  runtime Python 3.12 do curso e a fixação explícita da versão principal da imagem.
- Adicionada cobertura de CI que cria o dev container completo, executa seu comando de configuração,
  verifica as dependências e executa a suíte de testes raiz como o usuário não root `vscode` .
  Um teste de contrato offline impede que as atualizações da imagem alterem silenciosamente o Python
  sem atualizar a matriz de CI do curso.

## 10 de dezembro de 2026

- Adicionada a [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  para a opção **de prévia** de trazer seu próprio AKS. Ela aborda quando escolhê-la, o modelo operacional e as identidades compartilhados, as limitações da prévia
  e do modelo operacional e das identidades compartilhados, incluindo as limitações da prévia (incluindo a impossibilidade de implantar código-fonte, portanto é necessária uma
  imagem de contêiner), além de rede e permissões, e um passo a passo para implantar, invocar e monitorar.
  Ela inclui um agente de exemplo baseado em contêiner com um `azure.yaml` que usa
  `agentHosting`, e uma ferramenta `aks_preflight.py` que verifica um cluster AKS em relação aos requisitos documentados. Também inclui uma
  nova `aks-hosted-agents` skill e testes offline. O
  agente de exemplo e sua imagem de contêiner foram executados em uma implantação ativa `gpt-5.1` fora do AKS.
  O provisionamento do cluster, a implantação no AKS e o monitoramento seguem o Microsoft Learn e o exemplo
  oficial, e não foram executados de ponta a ponta, pois exigem uma assinatura habilitada para a prévia e
  nós Kata faturáveis.
- Adicionado um [laboratório de agente com prompt salvo e harness do Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Os alunos podem comparar uma definição de prompt versionada, um harness de prévia com um espaço de trabalho de arquivos por conversa e o runtime Python hospedado existente. O exemplo do harness permite ler arquivos
  e gravá-los/sem
  habilitar comandos de shell, busca na Web ou subagentes.
- Atualizados os exemplos executáveis para componentes do SDK compatíveis e fixados. Corrigidos o registro do DevUI,
  a indexação do vector store, as entradas de avaliação, a implantação hospedada, a reprodução de conversas do ChatKit,
  a descoberta autenticada do Toolbox e o tratamento de solicitações/e respostas A2A.
- Expandida a [CI do curso](./README.md#validate-the-samples) da compilação de bytes e dos links para documentos alterados
  para testes de contrato em runtime, verificações do frontend e criações de contêineres que iniciam os agentes hospedados da Lesson 4
  e da Lesson 8 no AKS, verificações das definições do azd e todos os arquivos Markdown mantidos.
  Pull requests e execuções semanais não precisam de credenciais do Azure. Um teste manual separado pode
  ter como alvo uma implantação hospedada existente, uma implantação padrão de prompt ou uma implantação de harness gerenciado. Os workflows do GitHub Actions
  são verificados com actionlint, incluindo os modelos de implantação e avaliação da Lesson 13.
  A primeira execução hospedada no GitHub encontrou dois defeitos que as execuções locais não detectaram: o lychee 0.24 reempacotou
  seu arquivo; por isso, o verificador de links foi atualizado para `lychee-action` 2.9.0, e as sondagens do contêiner
  agora repetem a tentativa diante de qualquer erro de conexão, pois o Docker no Linux reinicia uma conexão com uma porta publicada
  até que o servidor dentro do contêiner esteja escutando.
- Ampliado o Dependabot para incluir, além do GitHub Actions, os sete conjuntos de requisitos Python fixados, o frontend do ChatKit
  e as imagens base dos contêineres. As atualizações são agrupadas em pull requests semanais, após um
  período de espera de sete dias, para que o workflow de validação do curso as teste antes da integração.
- Atualizada a cadeia de ferramentas validada para **azd 1.40.2** e a extensão **Foundry agents 1.3.1**
  (anterior. Os pull requests testam essas versões fixadas. A execução semanal também testa `1.0.0-beta.22`)a versão mais recente do azd e
  a extensão mais recente, `azd ext install microsoft.foundry`que é o caminho de instalação ensinado pelas lições; assim, uma nova versão upstream aparece ali
  antes de chegar aos alunos. O
  `microsoft.foundry` pacote não inclui a extensão Beta de avaliações
  (`azure.ai.evaluations`, usada por `azd ai eval`) nem a extensão Beta de conjuntos de dados
  (`azure.ai.dataset`, usada por `azd ai dataset`); as lições que precisam delas as instalam explicitamente.
  Uma execução de instalação limpa mostrou que os comandos de conjuntos de dados da limpeza da Lesson 9 não passavam na
  verificação da documentação até que essa extensão fosse fixada.
- Adicionados testes offline de contrato do repositório (`tests/test_repository_contracts.py`). A execução da verificação de CI
  em um manifesto deliberadamente incorreto mostrou que `azd ai agent doctor --local-only` não
  verifica se existe um ponto de entrada para implantação de código; por isso, os testes verificam a pasta do projeto, o ponto de entrada, o Dockerfile e as variáveis documentadas de cada definição do azd.
  Eles também falham quando uma suíte de testes não está conectada à CI e examinam o código-fonte em busca de modelos aposentados, clientes legados e identificadores ou segredos ativos.
  Cada regra foi confirmada como capaz de falhar diante de uma violação inserida intencionalmente, sem imprimir o valor correspondente.
  Cada regra foi confirmada como capaz de falhar diante de uma violação inserida intencionalmente, sem imprimir o valor correspondente.
- Adicionada uma verificação de documentação, `.github/scripts/check_azd_docs.py`, que resolve `azd` comandos em
  exemplos Markdown e blocos do GitHub Actions `run:` em relação ao `--help`da CLI instalada e falha
  quando encontra um subcomando ou sinalizador desconhecido. Ela é executada na CI com as versões da extensão fixadas em
  `.github/azd-extensions.txt`, e semanalmente com a versão mais recente, para detectar a renomeação de um sinalizador
  antes que um aluno se depare com ela. A execução local final, em uma configuração limpa do azd contendo apenas as extensões
  fixadas, verificou 337 comandos (64 diferentes) sem comandos obsoletos. Uma verificação anterior
  de um documento com seis erros inseridos intencionalmente relatou todos os seis.
- Documentado o ciclo de vida dos modelos e adicionada uma verificação semanal. O Microsoft Learn lista `gpt-5-codex` como estando em processo de aposentadoria
  em 17 de março de 2027 e `gpt-5.1` em 13 de julho de 2027; por isso, o README raiz e `AGENTS.md` agora informam essas datas e
  explicam como migrar para um modelo mais novo. `.github/scripts/check_model_lifecycle.py` lê a programação de
  aposentadorias do Learn, encontra todos os modelos mencionados nos arquivos e emite um aviso 180 dias antes da aposentadoria e
  falha 60 dias antes. Ela é executada na programação semanal, e não nos pull requests. Os próprios modelos do curso
  não foram alterados e ainda exigem uma decisão antes dessas datas.
- Executadas as Lessons 1–7 em um projeto ativo do Microsoft Foundry (`gpt-5.1`) e corrigidos os problemas encontrados.
  Agora, o cliente da Lesson 7 lê o Agent Card do A2A antes de chamar o servidor, e o servidor não
  repete mais a resposta final. A primeira execução de smoke test do agente hospedado da Lesson 4 respondeu a uma solicitação
  fora do tópico; por isso, as instruções de escopo ficaram mais rigorosas e todo o conjunto de smoke tests passou. Um
  exemplo da Lesson 2 que exige um token pessoal do GitHub não foi executado, e as etapas de armazenamento próprio
  e de hospedagem de recursos da Lesson 5 não foram testadas em um ambiente ativo.
- Adicionada a [Lesson 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (de prévia), com um
  ciclo de otimização orientado por avaliação e revisão de candidatos. O vencedor em execução real melhorou a pontuação medida,
  mas se ajustou demais ao pequeno conjunto de dados; por isso, a lição exige uma avaliação com dados reservados antes do uso.
- Adicionada a [Lesson 10: Routines](./lesson-10-routines/README.md) (de prévia), com execuções de agentes agendadas e
  acionadas por eventos, histórico de execuções, gerenciamento do ciclo de vida e limpeza. Rotinas únicas e cron de cinco minutos
  foram testadas em ambiente ativo; os fluxos acionados por eventos permanecem documentados, mas não verificados.
- Adicionada a [Lesson 11: Voice Agents](./lesson-11-voice-agents/README.md), abordando o caminho de voz gerenciada em disponibilidade geral
  e os limites da prévia em torno de recursos em tempo real, telefonia e recursos relacionados. Clientes de texto digitado e WAV
  foram testados em ambiente ativo; um ambiente limpo `azd deploy` e a entrada por microfone permanecem sem verificação.
- Adicionada a [Lesson 12: Production Monitoring](./lesson-12-production-monitoring/README.md), abordando
  rastreamentos do Application Insights, KQL e avaliação contínua. As consultas finais filtradas de execuções, volume e
  erros foram executadas novamente em ambiente ativo e contam os spans do agente no servidor uma única vez.
- Adicionada a [Lesson 13: CI/CD para agentes](./lesson-13-agent-cicd/README.md), com modelos do GitHub Actions
  para verificações offline de pull requests, smoke tests de preparação, critérios de aprovação de avaliação, promoção e reversão.
  Os comandos foram executados novamente em um projeto temporário; não foi executada uma execução hospedada no GitHub nem
  `azd pipeline config` foi executado.
- Adicionada a [Lesson 14: Memory and Skills](./lesson-14-memory-and-skills/README.md) (de prévia), abordando
  memória entre conversas, isolamento de usuários, exclusão de memória e skills reutilizáveis versionadas. Os
  fluxos de trabalho do SDK foram testados em ambiente ativo; as `azd ai skill` operações da CLI permanecem sem verificação.

## 2 de dezembro de 2026

### Adicionada a
- **escolha do tipo de agente** na Lesson 1: agentes de prompt do Foundry, agentes de prompt com voz e agentes hospedados;
  chamadas diretas à API Responses; agentes declarativos e de mecanismo personalizado do Microsoft 365 Copilot; e
  o harness do Microsoft Copilot como opção de runtime, não como outro tipo de agente.
- Conexões breves nas Lessons 4–7 explicando por que o Developer Onboarding Agent usa um agente
  hospedado, como os toolboxes abrangem tipos de agentes e como os subagentes integrados diferem dos pares A2A em rede.
- Uma comparação de produção, um item de checklist de governança de runtime e um exercício de classificação de cenários
  na Lesson 5, além de links para fontes atuais em todas as lições.

### Atualizado
- O conteúdo atualizado foi validado em relação à documentação da Microsoft em **2 de dezembro de 2026**. O Microsoft
  Copilot harness no Foundry continua em **(prévia)**, com seleção apenas na criação, sem suporte a
  modelos próprios e sem recomendação para produção.
- Diferenciada a atualização do Copilot Studio **(em prévia)**, que cria um novo agente de harness a partir de um
  agente padrão, da escolha de runtime exclusiva no momento da criação do Foundry.
- Corrigidas orientações legadas: **Azure AI User → Foundry User**, gratuito/rastreamento sempre ativo →
  telemetria configurada explicitamente, com possíveis cobranças; migração em andamento → o exemplo já
  migrado; e afirmações sobre o Code Interpreter → o exemplo de codificação somente com modelo que é fornecido.
- Separada a rede privada da opção básica de armazenamento/padrão: a rede virtual própria
  é compatível com ambas. Preservada a distinção entre Hosted Agent e Capability Host.
- Sinalizados trechos anteriores do SDK do Toolbox como históricos ou ilustrativos e incluídas referências às orientações atuais de gerenciamento,
  sem alterar exemplos de código nem dependências fixadas. Esclarecido que o guia de migração
  registra as assinaturas do SDK de julho, e não as versões atuais das dependências.
- Substituído o espaço reservado sobre opções futuras de hospedagem no README raiz pela visão geral dos tipos de agentes e
  atualizada para o passado a orientação sobre a aposentadoria do GitHub Models.
- Corrigidos links de recursos do ChatKit e do A2A que haviam mudado, vinculada a documentação Learn do MCP em vez de seu
  endpoint programático e removida uma entrada inexistente do plano de implementação da Lesson 4.

### Descontinuado / Removidos
- **fluxos de trabalho declarativos do Foundry (em prévia) aposentados em 1º de dezembro de 2026.** Use orquestração
  baseada em código com o Microsoft Agent Framework em um agente hospedado. Isso não descontinua os fluxos de trabalho do Agent
  Framework. Consulte as [orientações de migração do serviço](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` continua sendo uma referência ao SDK de julho de 2026, não um guia de alterações do serviço.

## 13 de julho de 2026

### Adicionada
- **higiene do repositório para compartilhamento público** — reforçada `.gitignore` com seções específicas para
  Python / notebooks / segredos / sistemas operacionais (variantes de arquivos env `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), mantendo todos os arquivos `*.env.example`
  rastreados. Adicionados este `CHANGELOG.md`, um `AGENTS.md` guia do agente/para colaboradores e skills do curso
  arquivos.

### Alterado
- Preparado o repositório para compartilhamento público: removidos identificadores pessoais e de ambientes ativos
  (— nomes de contas, projetos, grupos de recursos e identidades —) da documentação publicada, e retirado do repositório o relatório interno de análise de lacunas da
  modernização/; seu resumo voltado aos alunos agora está nesta (página, voltada aos alunos, está neste
  registro de alterações).

## [2026 Foundry modernisation]

Uma atualização técnica, terminológica e curricular completa, alinhando o curso à plataforma
**Microsoft Foundry 2026** . Consulte `MIGRATION-GUIDE.md` os detalhes da migração no nível do código.

### Adicionada
- **Lesson 5 – Production Hosted Agents** (`lesson-5-hosted-agents-production/`): Hosted Agents versus
  Capability Hosts, Cosmos DB próprio / Storage / AI Search, memória e persistência de threads,
  fluxos de aprovação do Hosted MCP e um checklist de governança.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definir ferramentas uma vez e governá-las
  centralmente, além de um exemplo executável de consumo (`toolbox_agent.py`) que acessa um toolbox por meio de um
  único endpoint MCP.
- **Lesson 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): expor um agente usando o padrão aberto
  Agent-to-Agent (A2A) protocol (`a2a_server.py`) e consumir um agente remoto como par
  (`a2a_client.py`). Validado de ponta a ponta em ambiente ativo.
- **Agente de recomendação de tarefas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementa o Cenário 2 da Lição 1 usando o servidor MCP remoto do GitHub como ferramenta.
- **Script de configuração do armazenamento vetorial** (`setup_vector_store.py`): cria e preenche o armazenamento vetorial
  do qual o agente de busca de funcionários depende (referenciado anteriormente, mas ausente).
- **Teste smoke de CI + verificação estática** (`.github/workflows/smoke-test-hosted-agent.yml`): um `static` trabalho é executado
  `py_compile` e markdown-link-check em cada PR/push; um `smoke` trabalho executa a ação AI Smoke Test
  contra um agente hospedado implantado (OIDC, `workflow_dispatch`).
- **Pré-requisitos e orientações de configuração** adicionados a cada lição e ao README raiz
  (Python 3.12+, `az login`orientações sobre modelos, custos e limpeza).
- **Novo documento principal**: `MIGRATION-GUIDE.md`.

### Alterações
- **Mudança de marca**: *Azure AI Foundry* → **Microsoft Foundry** em todo o curso.
- **Migração do SDK** para a API atual do Microsoft Agent Framework — os exemplos agora usam
  `agent-framework` `1.2.0` com `FoundryChatClient` e a **API Responses**, substituindo os
  padrões `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` anteriores.
- **Dependências fixadas**: `requirements.txt` agora fixa `agent-framework`, `agent-framework-foundry`
  e pacotes relacionados em vez de instalar pré-lançamentos sem versões fixadas, tornando os exemplos reproduzíveis.
- **Variáveis de ambiente** alinhadas entre `deploy.py`, `agent.yaml`, `main.py` e os arquivos
  `.env.example` arquivos.
- Os diagramas de arquitetura do README e o/catálogo de cenários dos agentes foram reescritos para corresponder ao código publicado.

### Corrigido
- Corrigido o link quebrado no README raiz para a Lição 4 (`lesson-4-agentdeployment`).
- Criado o README da Lição 3, que estava vazio (avaliações + observabilidade).
- Substituído o padrão obsoleto `asyncio.get_event_loop().run_until_complete` no
  agente de recomendação de aprendizado.

### Obsoleto / Removido
- Removido todo o uso dos modelos descontinuados **GPT-4o / GPT-4.1** modelos. Agora, os exemplos de chat e avaliação usam
  **gpt-5.1**; os exemplos de programação usam **gpt-5-codex**.
- Documentado que **GitHub Models** será descontinuado em (30 de julho de 2026); o curso disponibiliza todos os modelos
  por meio do Microsoft Foundry e não depende do GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->