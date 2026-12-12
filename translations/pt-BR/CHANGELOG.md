# Registro de alterações

Todas as alterações notáveis em **Building AI Agents from Zero to Production** estão documentadas aqui.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Este curso é um currículo em constante evolução, e não um pacote de software com versões; por isso, as entradas são agrupadas
pela data em que um conjunto de alterações foi incorporado, e não por um número de versão semântica.

## 10 de dezembro de 2026

- Adicionado [Lição 8: Agentes hospedados no seu próprio cluster AKS](./lesson-8-hosted-agents-on-aks/README.md)
  para a **prévia** opção de usar seu próprio AKS. Abrange quando escolhê-la, o modelo operacional compartilhado
  e as identidades, as limitações da prévia (incluindo a ausência de implantação de código-fonte, portanto é necessária uma
  imagem de contêiner), rede e permissões, além de um passo a passo para implantação, invocação e monitoramento
  . Inclui um agente de exemplo baseado em contêiner com um `azure.yaml` que usa
  `agentHosting`, além de uma `aks_preflight.py` ferramenta que verifica se um cluster AKS atende aos requisitos
  documentados. Também inclui uma `aks-hosted-agents` skill e testes offline. O
  agente de exemplo e sua imagem de contêiner foram executados em uma `gpt-5.1` implantação ativa fora do AKS.
  O provisionamento do cluster, a implantação no AKS e o monitoramento seguem o Microsoft Learn e o exemplo
  oficial e não foram executados de ponta a ponta, pois exigem uma assinatura habilitada para a prévia e
  nós Kata pagos.
- Adicionado um [laboratório de agente com prompt salvo e harness do Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Os alunos podem comparar uma definição de prompt com controle de versão, um harness de prévia com um espaço de trabalho de arquivos por conversa e o runtime Python hospedado existente. O exemplo do harness permite ler arquivos
  e gravá-los/sem habilitar comandos de shell, busca na web ou subagentes.
  Atualizados os exemplos executáveis com componentes do SDK compatíveis e fixados em versões específicas. Corrigidos o registro do DevUI,
- a indexação do vector store, as entradas de avaliação, a implantação hospedada, a reprodução de conversas do ChatKit,
  a descoberta autenticada do Toolbox e o tratamento de solicitações
  e respostas do A2A./Expandida
- a CI do curso [da compilação de bytecode e dos links dos documentos alterados](./README.md#validate-the-samples) para incluir testes de contrato de runtime, verificações de frontend, compilações de contêiner que iniciam os agentes hospedados da Lição 4
  e do AKS da Lição 8, verificações das definições do azd e de todos os arquivos Markdown mantidos.
  Pull requests e execuções semanais não precisam de credenciais do Azure. Um teste manual de fumaça separado pode
  ter como alvo uma implantação hospedada existente, de prompt padrão ou de harness gerenciado. Os workflows do GitHub Actions
  são verificados com o actionlint, incluindo os modelos de implantação e avaliação da Lição 13.
  A primeira execução hospedada pelo GitHub encontrou dois defeitos que as execuções locais não detectaram: o lychee 0.24 reempacotou
  seu arquivo, então o verificador de links passou a usar
  a versão 2.9.0, e as sondagens do contêiner `lychee-action` agora repetem a tentativa diante de qualquer erro de conexão, pois o Docker no Linux redefine uma conexão com uma porta publicada
  até que o servidor dentro do contêiner esteja escutando.
  Expandido o Dependabot para incluir, além do GitHub Actions, os sete conjuntos de requisitos do Python fixados em versões específicas, o frontend do ChatKit
- e as imagens base do contêiner. As atualizações são agrupadas em pull requests semanais, após um
  período de espera de sete dias, para que o workflow de validação do curso as teste antes da mesclagem.
  Atualizada a cadeia de ferramentas validada para
- azd 1.40.2 **e a extensão do Foundry agents 1.3.1** anteriormente **. Os pull requests testam essas versões fixadas. A execução semanal também testa**
  (a versão mais recente do azd e `1.0.0-beta.22`), que é o método de instalação ensinado nas lições,
  para que uma nova versão upstream apareça ali antes de chegar aos alunos. O pacote `azd ext install microsoft.foundry`não inclui a extensão Beta evaluations
  , usada por
  `microsoft.foundry` ou a extensão Beta dataset
  (`azure.ai.evaluations`, usada por `azd ai eval`) ; as lições que precisam delas as instalam explicitamente.
  (`azure.ai.dataset`Uma execução de instalação limpa mostrou que os comandos de dataset na limpeza da Lição 9 não passavam na `azd ai dataset`)verificação da documentação até que essa extensão fosse fixada em uma versão específica.
  Adicionados testes offline de contrato do repositório
  . A execução da verificação de CI
- contra um manifesto deliberadamente inválido mostrou que (`tests/test_repository_contracts.py`)não
  verifica se existe um ponto de entrada de implantação de código; por isso, os testes verificam a pasta do projeto, o ponto de entrada, o Dockerfile e as variáveis documentadas de cada definição do azd. Eles também falham quando uma suíte de testes não está `azd ai agent doctor --local-only` integrada à CI e examinam as fontes em busca de modelos descontinuados, clientes legados e identificadores ou segredos ativos.
  Cada regra foi confirmada como falha diante de uma violação introduzida intencionalmente, sem imprimir o valor correspondente.
  Adicionada uma verificação da documentação,
  , que resolve os
  comandos nos exemplos Markdown e nos blocos do GitHub Actions
- em relação ao `.github/scripts/check_azd_docs.py`instalado da CLI e falha `azd` quando encontra um subcomando ou sinalizador desconhecido. Ela é executada na CI com as versões da extensão fixadas em
  , e semanalmente com a versão mais recente, para detectar a renomeação de um sinalizador `run:` antes que um aluno se depare com ela. A execução local final, em uma configuração limpa do azd contendo apenas as extensões `--help`fixadas, verificou 337 comandos
  distintos em 64
  `.github/azd-extensions.txt`sem nenhum comando obsoleto. Uma verificação anterior
  em um documento com seis erros introduzidos intencionalmente relatou os seis.
  Documentado o ciclo de vida dos modelos e adicionado um controle semanal. O Microsoft Learn lista (a descontinuação de) em 17 de março de 2027 e de
  em 13 de julho de 2027; por isso, o README raiz e
- agora informam isso e `gpt-5-codex` explicam como migrar para um modelo mais recente.
  lê o cronograma de `gpt-5.1` descontinuação do Learn, encontra todos os modelos mencionados nas fontes, avisa 180 dias antes da descontinuação e `AGENTS.md` falha 60 dias antes. É executado conforme a agenda semanal, e não nos pull requests. Os próprios modelos do curso
  não foram alterados e ainda exigem uma decisão antes dessas datas. `.github/scripts/check_model_lifecycle.py` Executadas as Lições 1–7 em um projeto ativo do Microsoft Foundry
  e corrigidos os problemas encontrados.
  Agora, o cliente da Lição 7 lê o Agent Card do A2A antes de chamar o servidor, e o servidor não repete mais
  a resposta final. O primeiro teste de fumaça ativo do agente hospedado da Lição 4 respondeu a uma
- solicitação fora do escopo, então as instruções de escopo ficaram mais rigorosas e todo o conjunto de testes de fumaça agora passa. Um (`gpt-5.1`) exemplo da Lição 2 que exige um token pessoal do GitHub não foi executado, e as etapas da Lição 5 para usar armazenamento próprio e
  hospedar recursos não foram executadas em um ambiente ativo.
  Adicionada
  Lição 9: Otimizador de agentes
  de prévia
  , com um ciclo de otimização orientado por avaliação e revisão de candidatos. O candidato vencedor em ambiente ativo melhorou a pontuação medida,
- mas se ajustou demais ao pequeno conjunto de dados; por isso, a lição exige uma avaliação com dados reservados antes do uso. [Adicionada](./lesson-9-agent-optimizer/README.md) (Lição 10: Rotinas)de prévia
  , com execuções agendadas e
  de agentes disparadas por eventos, histórico de execuções, gerenciamento do ciclo de vida e limpeza. Rotinas cron únicas e de cinco minutos
- foram testadas em ambiente ativo; os caminhos disparados por eventos continuam documentados, mas não foram verificados. [Adicionada](./lesson-10-routines/README.md) (Lição 11: Agentes de voz), abordando o caminho de voz gerenciada geralmente disponível e os limites da prévia em torno de recursos em tempo real, telefonia e funcionalidades relacionadas. Clientes com entrada de texto e WAV
  foram testados em ambiente ativo; um
  limpo e a entrada por microfone continuam sem verificação.
- Adicionada [Lição 12: Monitoramento em produção](./lesson-11-voice-agents/README.md), abordando
  rastreamentos do Application Insights, KQL e avaliação contínua. As consultas finais filtradas de execuções, volume e
  erros foram executadas novamente em ambiente ativo e contam os spans do agente no servidor uma única vez. `azd deploy` Adicionada
- Lição 13: CI [CD para agentes](./lesson-12-production-monitoring/README.md), com modelos do GitHub Actions
  para verificações offline de pull requests, testes de fumaça em staging, critérios de aprovação de avaliação, promoção e reversão.
  Os comandos foram executados novamente em um projeto temporário; nem uma execução hospedada pelo GitHub nem
- foi realizada. [Adicionada/Lição 14: Memória e Skills](./lesson-13-agent-cicd/README.md)de prévia
  , abordando
  memória entre conversas, isolamento de usuários, exclusão de memória e skills reutilizáveis com controle de versão. Os
  `azd pipeline config` workflows do SDK foram testados em ambiente ativo;
- as operações da CLI continuam sem verificação. [2 de dezembro de 2026](./lesson-14-memory-and-skills/README.md) (Adicionado)Como escolher um tipo de agente
  na Lição 1: prompt do Foundry, prompt baseado em voz e agentes hospedados;
  chamadas diretas à API Responses; agentes declarativos e de mecanismo personalizado do Microsoft 365 Copilot; e `azd ai skill` o harness do Microsoft Copilot como opção de runtime, não como outro tipo de agente.

## Conexões breves nas Lições 4–7 explicando por que o Developer Onboarding Agent usa um agente

### hospedado, como os toolboxes abrangem diferentes tipos de agentes e como os subagentes integrados diferem dos pares A2A em rede.
- **Uma comparação de produção, um item de lista de verificação de governança de runtime e um exercício de classificação de cenários** na Lição 5, além de links para fontes atuais em todas as lições.
  Alterado
  Validada a atualização com base na documentação da Microsoft
- em 2 de dezembro de 2026
  O harness do Microsoft
- Copilot no Foundry continua em
  prévia

### com seleção apenas na criação, sem suporte a
- modelos próprios e sem recomendação para produção. **Diferenciada a atualização do Copilot Studio**. em prévia
  que cria um novo agente de harness a partir de um **(agente padrão, da escolha de runtime do Foundry, disponível apenas na criação.)**, Corrigidas orientações legadas:
  Azure AI User → Foundry User
- gratuito **(rastreamento sempre ativo →)**, telemetria configurada explicitamente, com possíveis cobranças; migração em andamento → o exemplo já
  migrado; e alegações sobre o Code Interpreter → o exemplo de codificação baseado apenas em modelo fornecido.
- Separada a rede privada da opção básica de armazenamento **padrão: a rede virtual própria**, é compatível com ambas. Mantida a distinção entre Hosted Agent e Capability Host./Indicados trechos anteriores do SDK do Toolbox como históricos ou ilustrativos e incluídas referências à documentação de gerenciamento
  atual, sem alterar os exemplos de código nem as dependências fixadas. Esclarecido que o guia de migração
  registra as assinaturas do SDK de julho, e não as versões atuais das dependências.
- Substituído o marcador de posição sobre futuras opções de hospedagem no README raiz pela visão geral dos tipos de agente e/alterada para o passado a orientação sobre a descontinuação do GitHub Models.
  Corrigidos links movidos para recursos do ChatKit e do A2A, vinculado o conteúdo do Learn sobre MCP em vez de seu
- endpoint programático e removida da Lição 4 uma entrada inexistente do plano de implementação.
  Descontinuados
  Removidos
- workflows declarativos do Foundry
  de prévia
- descontinuados em 1º de dezembro de 2026
  Use orquestração

### baseada em código com o Microsoft Agent Framework em um agente hospedado. Isso não descontinua os workflows do Agent / Framework. Consulte as
- **orientações de migração do serviço (continua sendo uma referência do SDK de julho de 2026, não um guia de alterações do serviço.) 13 de julho de 2026.** Adicionado
  Higiene do repositório para compartilhamento público
  — reforçada [com seções dedicadas para](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` Python

## notebooks

### segredos
- **e sistemas operacionais** e variantes de arquivos de ambiente, `.gitignore` mantendo todos os
  arquivos sob controle de versão. Adicionados este / , um guia de / agente / para colaboradores e arquivos de skills do curso. (Alterado `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)Preparado o repositório para compartilhamento público: removidos dos documentos publicados identificadores pessoais e de ambientes ativos `*.env.example`
  — nomes de contas, projetos, grupos de recursos e identidades — `CHANGELOG.md`e retirado do repositório o relatório interno de `AGENTS.md` modernização/da análise de lacunas; seu resumo para os alunos está neste
  registro de alterações

### Uma atualização técnica, terminológica e curricular completa, alinhando o curso à plataforma
- Microsoft Foundry 2026
  (. Consulte) para ver os detalhes da migração no código.
  Adicionada/Lição 5 – Agentes hospedados em produção (: Hosted Agents vs
  Capability Hosts, Cosmos DB próprio).

## [2026 Foundry modernisation]

Storage
**AI Search, memória e persistência de threads,** workflows de aprovação de MCP hospedado e uma lista de verificação de governança. `MIGRATION-GUIDE.md` Lição 6 – Microsoft Toolbox

### : defina ferramentas uma única vez e gerencie-as
- **centralmente, além de um exemplo executável de consumo** (`lesson-5-hosted-agents-production/`)que acessa um toolbox por meio de um
  único endpoint MCP. / Lição 7 – Multi-Agent & A2A / : exponha um agente por meio do protocolo aberto
  Agent-to-Agent
- **A2A** (`lesson-6-toolbox/`)e consuma um agente remoto como par
  . Validado de ponta a ponta em ambiente ativo. (`toolbox_agent.py`) Agente de recomendação de tarefas
  implementa o Cenário 2 da Lição 1 usando o servidor MCP remoto do GitHub como ferramenta.
- **Script de configuração do vector store** (`lesson-7-multi-agent-a2a/`): cria e preenche o vector store
  do qual o agente de busca de funcionários depende (— mencionado anteriormente, mas ausente.) — (`a2a_server.py`) —
  (`a2a_client.py`)—
- **—** (`lesson-2-agent-development/task-recommendation-agent.py`):
  —
- **—** (`setup_vector_store.py`)—
  — (—).
- **Teste de fumaça de CI + verificação estática** (`.github/workflows/smoke-test-hosted-agent.yml`): um `static` job executa
  `py_compile` e markdown-link-check em cada PR/push; um `smoke` job executa o AI Smoke Test
  ação contra um agente hospedado implantado (OIDC, `workflow_dispatch`).
- **Pré-requisitos e orientações de configuração** adicionados a cada aula e ao README raiz
  (Python 3.12+, `az login`, orientações sobre modelos, custos e limpeza).
- **Novo documento principal**: `MIGRATION-GUIDE.md`.

### Alterações
- **Rebranding**: *Azure AI Foundry* → **Microsoft Foundry** em todo o curso.
- **Migração do SDK** para a interface atual do Microsoft Agent Framework — os exemplos agora usam
  `agent-framework` `1.2.0` com `FoundryChatClient` e a **Responses API**, substituindo os
  anteriores `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` padrões.
- **Dependências fixadas**: `requirements.txt` agora fixa `agent-framework`, `agent-framework-foundry`
  e pacotes relacionados, em vez de instalar versões de pré-lançamento sem versão fixada, tornando os exemplos reproduzíveis.
- **Variáveis de ambiente** alinhadas em `deploy.py`, `agent.yaml`, `main.py` e nos
  `.env.example` arquivos.
- Diagramas de arquitetura do README e o catálogo de cenários de agentes/reescritos para corresponder ao código disponibilizado.

### Corrigido
- Corrigido o link quebrado no README raiz para a Lição 4 (`lesson-4-agentdeployment`).
- Criado o README da Lição 3, que estava vazio (avaliações + observabilidade).
- Substituído o padrão `asyncio.get_event_loop().run_until_complete` obsoleto no
  agente de recomendação de aprendizado.

### Descontinuado / Removido
- Removido todo o uso dos modelos descontinuados **GPT-4o / GPT-4.1** . Os exemplos de chat e avaliação agora usam
  **gpt-5.1**; os exemplos de programação usam **gpt-5-codex**.
- Documentado que **GitHub Models** será descontinuado em (30 de julho de 2026); o curso oferece todos os modelos
  por meio do Microsoft Foundry e não depende do GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->